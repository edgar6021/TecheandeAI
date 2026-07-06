from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.db.session import SessionLocal, init_db
from app.models import (
    BotConfig,
    Channel,
    Conversation,
    ConversationStatus,
    Customer,
    KnowledgeChunk,
    KnowledgeDocument,
    Message,
    Plan,
    Role,
    SenderType,
    Tenant,
    Ticket,
    TicketPriority,
    TicketStatus,
    User,
)
from app.services.tickets import next_ticket_code


DEMO_KNOWLEDGE = {
    "FAQ soporte fibra": """
Si el cliente no tiene internet, validar si el router esta encendido, si la luz LOS esta roja,
si hay cortes reportados en zona y si otros dispositivos navegan. Para reinicio recomendado:
desconectar energia por 30 segundos y volver a conectar.

Si el WiFi esta lento, recomendar prueba por cable, revisar ubicacion del router, separar redes
2.4 GHz y 5 GHz, y validar cantidad de dispositivos conectados.

Los tickets de falla masiva deben escalarse a NOC. Los tickets de visita tecnica se programan
en ventanas de 2 horas y requieren confirmar direccion y telefono de contacto.
""",
    "Politicas comerciales": """
El bot no puede aprobar descuentos, cambios de plan, pagos, devoluciones ni cancelaciones.
Estas acciones requieren validacion humana, verificacion de identidad y registro de auditoria.

La retencion debe registrar motivo de baja, competidor mencionado, precio ofrecido y nivel de
riesgo. Las ofertas de retencion solo pueden aplicarse por asesores autorizados.
""",
    "Preguntas frecuentes": """
El horario de soporte humano es de lunes a sabado de 08:00 a 20:00. El bot atiende 24/7.
El pago puede realizarse por canales autorizados, pero el bot solo informa estado simulado.
La instalacion de fibra normalmente toma de 24 a 72 horas segun cobertura.
""",
}


def seed_demo_data(db: Session) -> None:
    tenant = db.scalar(select(Tenant).where(Tenant.slug == "techeande-demo"))
    if not tenant:
        tenant = Tenant(name="Techeande Telecom Demo", slug="techeande-demo")
        db.add(tenant)
        db.commit()
        db.refresh(tenant)

    users = [
        ("admin@techeande.demo", "Admin Demo", Role.admin),
        ("supervisor@techeande.demo", "Supervisor Demo", Role.supervisor),
        ("agente@techeande.demo", "Agente Demo", Role.agent),
        ("analista@techeande.demo", "Analista Demo", Role.analyst),
    ]
    for email, full_name, role in users:
        exists = db.scalar(select(User).where(User.email == email))
        if not exists:
            db.add(
                User(
                    tenant_id=tenant.id,
                    email=email,
                    full_name=full_name,
                    role=role,
                    hashed_password=get_password_hash("Demo12345!"),
                )
            )

    plans = [
        ("Fibra Hogar 100", 14900, 100, 8, 0, "Plan de entrada para navegacion, clases y redes sociales."),
        ("Fibra Hogar 300", 22900, 300, 20, 80, "Plan equilibrado para streaming, teletrabajo y familia."),
        ("Fibra Max 600", 34900, 600, 40, 120, "Plan premium para hogares intensivos, gaming y multiples pantallas."),
        ("PyME Pro 800", 59900, 800, 80, 0, "Plan empresarial con prioridad de soporte y respaldo 4G simulado."),
    ]
    for name, price, speed, gb, channels, description in plans:
        exists = db.scalar(select(Plan).where(Plan.tenant_id == tenant.id, Plan.name == name))
        if not exists:
            db.add(
                Plan(
                    tenant_id=tenant.id,
                    name=name,
                    monthly_price_cents=price,
                    internet_speed_mbps=speed,
                    mobile_gb=gb,
                    tv_channels=channels,
                    description=description,
                )
            )

    customers = [
        ("CLI-1001", "Maria Fernanda Rojas", "+59170010001", "maria@demo.bo", "1234", "Fibra Hogar 300", "al_dia", 0, True),
        ("CLI-1002", "Carlos Medina", "+59170010002", "carlos@demo.bo", "5678", "Fibra Hogar 100", "mora", 18900, False),
        ("CLI-1003", "Andes Market SRL", "+59170010003", "soporte@andesmarket.bo", "7788", "PyME Pro 800", "al_dia", 0, True),
    ]
    created_customers: list[Customer] = []
    for external_id, full_name, phone, email, last4, plan, billing_status, balance, verified in customers:
        customer = db.scalar(select(Customer).where(Customer.tenant_id == tenant.id, Customer.external_id == external_id))
        if not customer:
            customer = Customer(
                tenant_id=tenant.id,
                external_id=external_id,
                full_name=full_name,
                phone=phone,
                email=email,
                document_last4=last4,
                plan_name=plan,
                billing_status=billing_status,
                balance_cents=balance,
                verified_at=datetime.now(timezone.utc) if verified else None,
            )
            db.add(customer)
            db.flush()
        created_customers.append(customer)

    for title, content in DEMO_KNOWLEDGE.items():
        exists = db.scalar(select(KnowledgeDocument).where(KnowledgeDocument.tenant_id == tenant.id, KnowledgeDocument.title == title))
        if not exists:
            document = KnowledgeDocument(tenant_id=tenant.id, title=title, source_type="demo")
            db.add(document)
            db.flush()
            db.add(KnowledgeChunk(tenant_id=tenant.id, document_id=document.id, content=content.strip()))

    defaults = {
        "guardrails": {
            "human_validation_required": ["cancelaciones", "pagos", "cambios_de_plan", "descuentos"],
            "pii_policy": "mask_until_verified",
            "prompt_injection": "handoff_and_audit",
        },
        "channels": {"webchat": True, "whatsapp": True, "voice": False},
        "sla": {"first_response_seconds": 5, "human_handoff_minutes": 10},
    }
    for key, value in defaults.items():
        exists = db.scalar(select(BotConfig).where(BotConfig.tenant_id == tenant.id, BotConfig.key == key))
        if not exists:
            db.add(BotConfig(tenant_id=tenant.id, key=key, value=value))

    if created_customers:
        existing_conversation = db.scalar(select(Conversation).where(Conversation.tenant_id == tenant.id))
        if not existing_conversation:
            conversation = Conversation(
                tenant_id=tenant.id,
                customer_id=created_customers[0].id,
                channel=Channel.webchat,
                status=ConversationStatus.open,
                intent="technical_support",
            )
            db.add(conversation)
            db.flush()
            db.add_all(
                [
                    Message(
                        conversation_id=conversation.id,
                        sender_type=SenderType.customer,
                        content="Mi internet esta lento desde anoche",
                        message_metadata={"demo": True},
                    ),
                    Message(
                        conversation_id=conversation.id,
                        sender_type=SenderType.bot,
                        content="Vamos a validar el router y la red WiFi. Si persiste, puedo abrir un ticket tecnico.",
                        message_metadata={"intent": "technical_support", "demo": True},
                    ),
                ]
            )
            db.add(
                Ticket(
                    tenant_id=tenant.id,
                    customer_id=created_customers[1].id,
                    code=next_ticket_code(db),
                    category="facturacion",
                    priority=TicketPriority.medium,
                    status=TicketStatus.open,
                    subject="Revision de cobro duplicado",
                    description="Cliente reporta cobro duplicado en factura simulada de junio.",
                )
            )
    db.commit()


def main() -> None:
    init_db()
    with SessionLocal() as db:
        seed_demo_data(db)


if __name__ == "__main__":
    main()

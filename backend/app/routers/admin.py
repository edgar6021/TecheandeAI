import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.security import mask_email, mask_phone
from app.db.session import get_db
from app.deps import require_roles
from app.models import (
    AuditLog,
    BotConfig,
    Conversation,
    ConversationStatus,
    Customer,
    KnowledgeDocument,
    Message,
    Plan,
    Role,
    Ticket,
    TicketStatus,
    User,
)
from app.schemas import (
    AuditLogRead,
    BotConfigRead,
    BotConfigUpdate,
    CustomerSafeRead,
    KnowledgeDocumentCreate,
    KnowledgeDocumentRead,
    MessageRead,
    MetricsResponse,
    PlanRead,
    TicketCreate,
    TicketRead,
    TicketUpdate,
)
from app.services.audit import write_audit_log
from app.services.rag import create_document_with_chunks
from app.services.tickets import create_ticket

router = APIRouter(prefix="/api/admin", tags=["admin"])


AdminUser = Depends(require_roles(Role.admin, Role.supervisor, Role.agent, Role.analyst))
ConfigUser = Depends(require_roles(Role.admin, Role.supervisor))


@router.get("/metrics", response_model=MetricsResponse)
def metrics(current_user: User = AdminUser, db: Session = Depends(get_db)) -> MetricsResponse:
    tenant_id = current_user.tenant_id
    active_conversations = db.scalar(
        select(func.count()).select_from(Conversation).where(Conversation.tenant_id == tenant_id, Conversation.status != ConversationStatus.closed)
    )
    waiting_human = db.scalar(
        select(func.count()).select_from(Conversation).where(Conversation.tenant_id == tenant_id, Conversation.status == ConversationStatus.waiting_human)
    )
    open_tickets = db.scalar(
        select(func.count()).select_from(Ticket).where(Ticket.tenant_id == tenant_id, Ticket.status.in_([TicketStatus.open, TicketStatus.in_progress]))
    )
    resolved_tickets = db.scalar(
        select(func.count()).select_from(Ticket).where(Ticket.tenant_id == tenant_id, Ticket.status == TicketStatus.resolved)
    )
    sales_leads = db.scalar(
        select(func.count()).select_from(Conversation).where(Conversation.tenant_id == tenant_id, Conversation.intent == "sales")
    )
    retention_risk = db.scalar(
        select(func.count()).select_from(Conversation).where(Conversation.tenant_id == tenant_id, Conversation.intent == "retention")
    )
    total = active_conversations or 1
    containment_rate = round(1 - ((waiting_human or 0) / total), 2)
    return MetricsResponse(
        active_conversations=active_conversations or 0,
        waiting_human=waiting_human or 0,
        open_tickets=open_tickets or 0,
        resolved_tickets=resolved_tickets or 0,
        containment_rate=containment_rate,
        avg_first_response_seconds=3,
        sales_leads=sales_leads or 0,
        retention_risk=retention_risk or 0,
    )


@router.get("/conversations")
def list_conversations(current_user: User = AdminUser, db: Session = Depends(get_db)) -> list[dict]:
    conversations = db.scalars(
        select(Conversation)
        .options(selectinload(Conversation.customer))
        .where(Conversation.tenant_id == current_user.tenant_id)
        .order_by(Conversation.last_message_at.desc())
        .limit(50)
    ).all()
    return [
        {
            "id": str(item.id),
            "channel": item.channel.value,
            "status": item.status.value,
            "intent": item.intent,
            "risk_level": item.risk_level,
            "last_message_at": item.last_message_at.isoformat(),
            "customer_name": item.customer.full_name if item.customer else "Visitante",
            "customer_phone": mask_phone(item.customer.phone) if item.customer else None,
        }
        for item in conversations
    ]


@router.get("/conversations/{conversation_id}/messages", response_model=list[MessageRead])
def conversation_messages(
    conversation_id: uuid.UUID,
    current_user: User = AdminUser,
    db: Session = Depends(get_db),
) -> list[Message]:
    conversation = db.get(Conversation, conversation_id)
    if not conversation or conversation.tenant_id != current_user.tenant_id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return db.scalars(select(Message).where(Message.conversation_id == conversation_id).order_by(Message.created_at.asc())).all()


@router.patch("/conversations/{conversation_id}/assign")
def assign_conversation(
    conversation_id: uuid.UUID,
    request: Request,
    current_user: User = Depends(require_roles(Role.admin, Role.supervisor, Role.agent)),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    conversation = db.get(Conversation, conversation_id)
    if not conversation or conversation.tenant_id != current_user.tenant_id:
        raise HTTPException(status_code=404, detail="Conversation not found")
    conversation.assigned_user_id = current_user.id
    conversation.status = ConversationStatus.assigned
    conversation.last_message_at = datetime.now(timezone.utc)
    db.commit()
    write_audit_log(
        db,
        tenant_id=current_user.tenant_id,
        actor=current_user,
        action="conversation.assign",
        resource_type="conversation",
        resource_id=str(conversation.id),
        ip_address=request.client.host if request.client else None,
    )
    return {"status": "assigned"}


@router.get("/customers", response_model=list[CustomerSafeRead])
def list_customers(current_user: User = AdminUser, db: Session = Depends(get_db)) -> list[CustomerSafeRead]:
    customers = db.scalars(
        select(Customer).where(Customer.tenant_id == current_user.tenant_id).order_by(Customer.created_at.desc()).limit(100)
    ).all()
    can_view_balance = current_user.role in {Role.admin, Role.supervisor, Role.agent}
    return [
        CustomerSafeRead(
            id=customer.id,
            external_id=customer.external_id,
            full_name=customer.full_name,
            phone=mask_phone(customer.phone),
            email=mask_email(customer.email),
            plan_name=customer.plan_name,
            billing_status=customer.billing_status,
            balance_cents=customer.balance_cents if can_view_balance and customer.verified_at else None,
            verified=bool(customer.verified_at),
        )
        for customer in customers
    ]


@router.get("/plans", response_model=list[PlanRead])
def list_plans(current_user: User = AdminUser, db: Session = Depends(get_db)) -> list[Plan]:
    return db.scalars(select(Plan).where(Plan.tenant_id == current_user.tenant_id).order_by(Plan.monthly_price_cents.asc())).all()


@router.get("/tickets", response_model=list[TicketRead])
def list_tickets(current_user: User = AdminUser, db: Session = Depends(get_db)) -> list[Ticket]:
    return db.scalars(
        select(Ticket)
        .options(selectinload(Ticket.customer))
        .where(Ticket.tenant_id == current_user.tenant_id)
        .order_by(Ticket.created_at.desc())
        .limit(100)
    ).all()


@router.post("/tickets", response_model=TicketRead)
def create_ticket_endpoint(
    payload: TicketCreate,
    request: Request,
    current_user: User = Depends(require_roles(Role.admin, Role.supervisor, Role.agent)),
    db: Session = Depends(get_db),
) -> Ticket:
    ticket = create_ticket(
        db,
        tenant_id=current_user.tenant_id,
        customer_id=payload.customer_id,
        conversation_id=payload.conversation_id,
        category=payload.category,
        subject=payload.subject,
        description=payload.description,
        priority=payload.priority,
    )
    write_audit_log(
        db,
        tenant_id=current_user.tenant_id,
        actor=current_user,
        action="ticket.create",
        resource_type="ticket",
        resource_id=str(ticket.id),
        ip_address=request.client.host if request.client else None,
    )
    return ticket


@router.patch("/tickets/{ticket_id}", response_model=TicketRead)
def update_ticket(
    ticket_id: uuid.UUID,
    payload: TicketUpdate,
    request: Request,
    current_user: User = Depends(require_roles(Role.admin, Role.supervisor, Role.agent)),
    db: Session = Depends(get_db),
) -> Ticket:
    ticket = db.get(Ticket, ticket_id)
    if not ticket or ticket.tenant_id != current_user.tenant_id:
        raise HTTPException(status_code=404, detail="Ticket not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(ticket, field, value)
    db.commit()
    db.refresh(ticket)
    write_audit_log(
        db,
        tenant_id=current_user.tenant_id,
        actor=current_user,
        action="ticket.update",
        resource_type="ticket",
        resource_id=str(ticket.id),
        metadata={"changes": payload.model_dump(exclude_unset=True, mode="json")},
        ip_address=request.client.host if request.client else None,
    )
    return ticket


@router.get("/knowledge", response_model=list[KnowledgeDocumentRead])
def list_knowledge(current_user: User = AdminUser, db: Session = Depends(get_db)) -> list[KnowledgeDocumentRead]:
    documents = db.scalars(
        select(KnowledgeDocument)
        .options(selectinload(KnowledgeDocument.chunks))
        .where(KnowledgeDocument.tenant_id == current_user.tenant_id)
        .order_by(KnowledgeDocument.created_at.desc())
    ).all()
    return [
        KnowledgeDocumentRead(
            id=document.id,
            title=document.title,
            source_type=document.source_type,
            chunks=len(document.chunks),
            created_at=document.created_at,
        )
        for document in documents
    ]


@router.post("/knowledge", response_model=KnowledgeDocumentRead)
def create_knowledge(
    payload: KnowledgeDocumentCreate,
    request: Request,
    current_user: User = Depends(require_roles(Role.admin, Role.supervisor, Role.analyst)),
    db: Session = Depends(get_db),
) -> KnowledgeDocumentRead:
    document = create_document_with_chunks(
        db,
        tenant_id=current_user.tenant_id,
        title=payload.title,
        source_type=payload.source_type,
        content=payload.content,
    )
    write_audit_log(
        db,
        tenant_id=current_user.tenant_id,
        actor=current_user,
        action="knowledge.create",
        resource_type="knowledge_document",
        resource_id=str(document.id),
        ip_address=request.client.host if request.client else None,
    )
    return KnowledgeDocumentRead(
        id=document.id,
        title=document.title,
        source_type=document.source_type,
        chunks=len(document.chunks),
        created_at=document.created_at,
    )


@router.get("/bot-config", response_model=list[BotConfigRead])
def list_bot_config(current_user: User = ConfigUser, db: Session = Depends(get_db)) -> list[BotConfig]:
    return db.scalars(select(BotConfig).where(BotConfig.tenant_id == current_user.tenant_id).order_by(BotConfig.key.asc())).all()


@router.put("/bot-config/{key}", response_model=BotConfigRead)
def update_bot_config(
    key: str,
    payload: BotConfigUpdate,
    request: Request,
    current_user: User = ConfigUser,
    db: Session = Depends(get_db),
) -> BotConfig:
    config = db.scalar(select(BotConfig).where(BotConfig.tenant_id == current_user.tenant_id, BotConfig.key == key))
    if not config:
        config = BotConfig(tenant_id=current_user.tenant_id, key=key, value=payload.value)
        db.add(config)
    else:
        config.value = payload.value
    db.commit()
    db.refresh(config)
    write_audit_log(
        db,
        tenant_id=current_user.tenant_id,
        actor=current_user,
        action="bot_config.update",
        resource_type="bot_config",
        resource_id=key,
        metadata={"key": key},
        ip_address=request.client.host if request.client else None,
    )
    return config


@router.get("/audit-logs", response_model=list[AuditLogRead])
def list_audit_logs(current_user: User = Depends(require_roles(Role.admin, Role.supervisor)), db: Session = Depends(get_db)) -> list[AuditLog]:
    return db.scalars(
        select(AuditLog).where(AuditLog.tenant_id == current_user.tenant_id).order_by(AuditLog.created_at.desc()).limit(100)
    ).all()

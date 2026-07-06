from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import PlainTextResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import get_db
from app.models import Channel, Conversation, ConversationStatus, Customer, Message, SenderType, Tenant
from app.services.ai_orchestrator import TelcoAgentOrchestrator
from app.services.whatsapp import extract_whatsapp_messages, send_whatsapp_text

router = APIRouter(prefix="/api/whatsapp", tags=["whatsapp"])


def demo_tenant(db: Session) -> Tenant:
    tenant = db.scalar(select(Tenant).where(Tenant.slug == "techeande-demo"))
    if not tenant:
        tenant = Tenant(name="Techeande Telecom Demo", slug="techeande-demo")
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
    return tenant


@router.get("/webhook")
def verify_webhook(
    mode: str | None = Query(default=None, alias="hub.mode"),
    token: str | None = Query(default=None, alias="hub.verify_token"),
    challenge: str | None = Query(default=None, alias="hub.challenge"),
) -> PlainTextResponse:
    settings = get_settings()
    if mode == "subscribe" and token == settings.whatsapp_verify_token and challenge:
        return PlainTextResponse(challenge)
    raise HTTPException(status_code=403, detail="Invalid WhatsApp verify token")


@router.post("/webhook")
async def receive_webhook(request: Request, db: Session = Depends(get_db)) -> dict[str, str]:
    payload = await request.json()
    tenant = demo_tenant(db)
    messages = extract_whatsapp_messages(payload)

    for incoming in messages:
        customer = db.scalar(select(Customer).where(Customer.tenant_id == tenant.id, Customer.phone == incoming["from"]))
        if not customer:
            customer = Customer(
                tenant_id=tenant.id,
                full_name=f"WhatsApp {incoming['from'][-4:]}",
                phone=incoming["from"],
                document_last4="1234",
                plan_name="Fibra Hogar 300",
            )
            db.add(customer)
            db.commit()
            db.refresh(customer)

        conversation = db.scalar(
            select(Conversation)
            .where(
                Conversation.tenant_id == tenant.id,
                Conversation.customer_id == customer.id,
                Conversation.channel == Channel.whatsapp,
                Conversation.status != ConversationStatus.closed,
            )
            .order_by(Conversation.last_message_at.desc())
        )
        if not conversation:
            conversation = Conversation(tenant_id=tenant.id, customer_id=customer.id, channel=Channel.whatsapp)
            db.add(conversation)
            db.commit()
            db.refresh(conversation)

        db.add(
            Message(
                conversation_id=conversation.id,
                sender_type=SenderType.customer,
                content=incoming["text"],
                message_metadata={"channel": "whatsapp", "message_id": incoming["message_id"]},
            )
        )
        db.commit()

        orchestrator = TelcoAgentOrchestrator(db, tenant.id)
        result = orchestrator.respond(user_text=incoming["text"], customer=customer, conversation_id=conversation.id)
        conversation.intent = result.intent
        conversation.risk_level = result.risk_level
        conversation.status = ConversationStatus.waiting_human if result.handoff_required else ConversationStatus.open
        conversation.last_message_at = datetime.now(timezone.utc)
        db.add(
            Message(
                conversation_id=conversation.id,
                sender_type=SenderType.bot,
                content=result.response,
                message_metadata={"channel": "whatsapp", "intent": result.intent, "ticket_id": str(result.ticket_id) if result.ticket_id else None},
            )
        )
        db.commit()
        await send_whatsapp_text(incoming["from"], result.response)

    return {"status": "EVENT_RECEIVED"}

from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models import Channel, Conversation, ConversationStatus, Customer, Message, SenderType, Tenant
from app.schemas import MessageRead, WebChatMessageRequest, WebChatMessageResponse
from app.services.ai_orchestrator import TelcoAgentOrchestrator

router = APIRouter(prefix="/api/chat", tags=["chat"])


def demo_tenant(db: Session) -> Tenant:
    tenant = db.scalar(select(Tenant).where(Tenant.slug == "techeande-demo"))
    if not tenant:
        tenant = Tenant(name="Techeande Telecom Demo", slug="techeande-demo")
        db.add(tenant)
        db.commit()
        db.refresh(tenant)
    return tenant


def upsert_customer(db: Session, tenant_id, payload: WebChatMessageRequest) -> Customer | None:
    if not payload.phone and not payload.email and not payload.customer_name:
        return None

    customer = None
    if payload.phone:
        customer = db.scalar(select(Customer).where(Customer.tenant_id == tenant_id, Customer.phone == payload.phone))
    if not customer and payload.email:
        customer = db.scalar(select(Customer).where(Customer.tenant_id == tenant_id, Customer.email == payload.email))
    if not customer:
        customer = Customer(
            tenant_id=tenant_id,
            full_name=payload.customer_name or "Cliente web",
            phone=payload.phone,
            email=str(payload.email) if payload.email else None,
            document_last4="1234",
            plan_name="Fibra Hogar 300",
            billing_status="al_dia",
            balance_cents=0,
        )
        db.add(customer)
        db.flush()

    if payload.verification_last4 and customer.document_last4 == payload.verification_last4:
        customer.verified_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(customer)
    return customer


@router.post("/web/message", response_model=WebChatMessageResponse)
def webchat_message(payload: WebChatMessageRequest, db: Session = Depends(get_db)) -> WebChatMessageResponse:
    tenant = demo_tenant(db)
    customer = upsert_customer(db, tenant.id, payload)

    conversation = db.get(Conversation, payload.conversation_id) if payload.conversation_id else None
    if not conversation:
        conversation = Conversation(tenant_id=tenant.id, customer_id=customer.id if customer else None, channel=Channel.webchat)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
    elif customer and not conversation.customer_id:
        conversation.customer_id = customer.id

    customer_message = Message(
        conversation_id=conversation.id,
        sender_type=SenderType.customer,
        content=payload.content,
        message_metadata={"channel": "webchat"},
    )
    db.add(customer_message)
    db.commit()

    orchestrator = TelcoAgentOrchestrator(db, tenant.id)
    result = orchestrator.respond(user_text=payload.content, customer=customer, conversation_id=conversation.id)

    conversation.intent = result.intent
    conversation.risk_level = result.risk_level
    conversation.status = ConversationStatus.waiting_human if result.handoff_required else ConversationStatus.open
    conversation.last_message_at = datetime.now(timezone.utc)

    bot_message = Message(
        conversation_id=conversation.id,
        sender_type=SenderType.bot,
        content=result.response,
        message_metadata={
            "intent": result.intent,
            "risk_level": result.risk_level,
            "suggested_actions": result.suggested_actions,
        },
    )
    db.add(bot_message)
    db.commit()
    db.refresh(bot_message)

    return WebChatMessageResponse(
        conversation_id=conversation.id,
        message=MessageRead.model_validate(bot_message),
        intent=result.intent,
        handoff_required=result.handoff_required,
        ticket_id=result.ticket_id,
        suggested_actions=result.suggested_actions,
    )

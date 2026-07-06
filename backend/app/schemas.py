import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import Channel, ConversationStatus, Role, SenderType, TicketPriority, TicketStatus


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserRead"


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    full_name: str
    role: Role


class CustomerRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    external_id: str | None = None
    full_name: str
    phone: str | None = None
    email: str | None = None
    document_last4: str | None = None
    plan_name: str | None = None
    billing_status: str
    balance_cents: int
    verified_at: datetime | None = None


class CustomerSafeRead(BaseModel):
    id: uuid.UUID
    external_id: str | None = None
    full_name: str
    phone: str | None = None
    email: str | None = None
    plan_name: str | None = None
    billing_status: str
    balance_cents: int | None = None
    verified: bool


class PlanRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    monthly_price_cents: int
    internet_speed_mbps: int
    mobile_gb: int
    tv_channels: int
    description: str
    is_active: bool


class ConversationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    customer_id: uuid.UUID | None = None
    channel: Channel
    status: ConversationStatus
    intent: str | None = None
    risk_level: str
    last_message_at: datetime
    created_at: datetime
    customer: CustomerRead | None = None


class MessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    conversation_id: uuid.UUID
    sender_type: SenderType
    content: str
    message_metadata: dict[str, Any]
    created_at: datetime


class WebChatMessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=3000)
    conversation_id: uuid.UUID | None = None
    customer_name: str | None = Field(default=None, max_length=120)
    phone: str | None = Field(default=None, max_length=40)
    email: EmailStr | None = None
    verification_last4: str | None = Field(default=None, min_length=4, max_length=4)


class ChatAction(BaseModel):
    type: str
    label: str
    requires_human_validation: bool = False


class WebChatMessageResponse(BaseModel):
    conversation_id: uuid.UUID
    message: MessageRead
    intent: str
    handoff_required: bool
    ticket_id: uuid.UUID | None = None
    suggested_actions: list[ChatAction] = []


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    code: str
    customer_id: uuid.UUID | None = None
    conversation_id: uuid.UUID | None = None
    category: str
    priority: TicketPriority
    status: TicketStatus
    subject: str
    description: str
    created_at: datetime
    updated_at: datetime
    customer: CustomerRead | None = None


class TicketCreate(BaseModel):
    customer_id: uuid.UUID | None = None
    conversation_id: uuid.UUID | None = None
    category: str = Field(max_length=80)
    priority: TicketPriority = TicketPriority.medium
    subject: str = Field(max_length=180)
    description: str = Field(min_length=1)


class TicketUpdate(BaseModel):
    status: TicketStatus | None = None
    priority: TicketPriority | None = None
    assigned_user_id: uuid.UUID | None = None


class KnowledgeDocumentCreate(BaseModel):
    title: str = Field(max_length=180)
    source_type: str = "manual"
    content: str = Field(min_length=20)


class KnowledgeDocumentRead(BaseModel):
    id: uuid.UUID
    title: str
    source_type: str
    chunks: int
    created_at: datetime


class BotConfigRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    key: str
    value: dict[str, Any]


class BotConfigUpdate(BaseModel):
    value: dict[str, Any]


class MetricsResponse(BaseModel):
    active_conversations: int
    waiting_human: int
    open_tickets: int
    resolved_tickets: int
    containment_rate: float
    avg_first_response_seconds: int
    sales_leads: int
    retention_risk: int


class AuditLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    actor_user_id: uuid.UUID | None = None
    action: str
    resource_type: str
    resource_id: str | None = None
    metadata_json: dict[str, Any]
    ip_address: str | None = None
    created_at: datetime


TokenResponse.model_rebuild()

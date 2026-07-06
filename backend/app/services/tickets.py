from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Ticket, TicketPriority


def next_ticket_code(db: Session) -> str:
    count = db.scalar(select(func.count()).select_from(Ticket)) or 0
    return f"TCH-{count + 1001}"


def create_ticket(
    db: Session,
    *,
    tenant_id: UUID,
    customer_id: UUID | None,
    conversation_id: UUID | None,
    category: str,
    subject: str,
    description: str,
    priority: TicketPriority = TicketPriority.medium,
) -> Ticket:
    ticket = Ticket(
        tenant_id=tenant_id,
        customer_id=customer_id,
        conversation_id=conversation_id,
        code=next_ticket_code(db),
        category=category,
        priority=priority,
        subject=subject,
        description=description,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

import re
from uuid import UUID

from openai import OpenAI
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models import KnowledgeChunk, KnowledgeDocument, Plan


def split_into_chunks(content: str, max_chars: int = 900) -> list[str]:
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", content) if p.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if len(current) + len(paragraph) + 2 <= max_chars:
            current = f"{current}\n\n{paragraph}".strip()
        else:
            if current:
                chunks.append(current)
            current = paragraph
    if current:
        chunks.append(current)
    return chunks


def create_document_with_chunks(
    db: Session,
    *,
    tenant_id: UUID,
    title: str,
    source_type: str,
    content: str,
) -> KnowledgeDocument:
    settings = get_settings()
    document = KnowledgeDocument(tenant_id=tenant_id, title=title, source_type=source_type)
    db.add(document)
    db.flush()

    for chunk_text in split_into_chunks(content):
        embedding = None
        if settings.openai_api_key:
            embedding = generate_embedding(chunk_text)
        db.add(KnowledgeChunk(tenant_id=tenant_id, document_id=document.id, content=chunk_text, embedding=embedding))

    db.commit()
    db.refresh(document)
    return document


def generate_embedding(text: str) -> list[float] | None:
    settings = get_settings()
    if not settings.openai_api_key:
        return None
    client = OpenAI(api_key=settings.openai_api_key)
    response = client.embeddings.create(model=settings.openai_embedding_model, input=text)
    return response.data[0].embedding


def search_knowledge(db: Session, *, tenant_id: UUID, query: str, limit: int = 4) -> list[str]:
    settings = get_settings()
    if settings.openai_api_key and settings.database_url.startswith("postgresql"):
        query_embedding = generate_embedding(query)
        if query_embedding:
            chunks = db.scalars(
                select(KnowledgeChunk)
                .where(KnowledgeChunk.tenant_id == tenant_id, KnowledgeChunk.embedding.is_not(None))
                .order_by(KnowledgeChunk.embedding.cosine_distance(query_embedding))
                .limit(limit)
            ).all()
            if chunks:
                return [chunk.content for chunk in chunks]

    tokens = [token.lower() for token in re.findall(r"[a-zA-ZáéíóúÁÉÍÓÚñÑ0-9]{4,}", query)]
    clauses = []
    for token in tokens[:8]:
        clauses.append(func.lower(KnowledgeChunk.content).contains(token))

    statement = select(KnowledgeChunk).where(KnowledgeChunk.tenant_id == tenant_id)
    if clauses:
        statement = statement.where(*clauses[:2])
    statement = statement.order_by(KnowledgeChunk.created_at.desc()).limit(limit)
    chunks = db.scalars(statement).all()

    if not chunks:
        chunks = db.scalars(
            select(KnowledgeChunk)
            .where(KnowledgeChunk.tenant_id == tenant_id)
            .order_by(KnowledgeChunk.created_at.desc())
            .limit(limit)
        ).all()

    return [chunk.content for chunk in chunks]


def plan_context(db: Session, *, tenant_id: UUID) -> str:
    plans = db.scalars(select(Plan).where(Plan.tenant_id == tenant_id, Plan.is_active.is_(True))).all()
    lines = []
    for plan in plans:
        price = plan.monthly_price_cents / 100
        lines.append(
            f"{plan.name}: Bs {price:.2f}/mes, {plan.internet_speed_mbps} Mbps, "
            f"{plan.mobile_gb} GB movil, {plan.tv_channels} canales. {plan.description}"
        )
    return "\n".join(lines)

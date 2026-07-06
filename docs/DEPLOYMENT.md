# Despliegue con Docker

## Desarrollo local

Requisitos:

- Docker Desktop para `docker compose`.
- Node.js 22+ y npm 10+ para ejecutar Next.js localmente fuera de Docker.

```bash
cp .env.example .env
docker compose up --build
```

La primera ejecucion crea tablas y datos demo automaticamente.

## Variables obligatorias en produccion

```bash
SECRET_KEY=<valor-largo-aleatorio>
DATABASE_URL=postgresql+psycopg://user:password@postgres:5432/telcobot
OPENAI_API_KEY=<opcional-para-ia-real>
OPENAI_MODEL=gpt-5.5
WHATSAPP_VERIFY_TOKEN=<token-webhook>
WHATSAPP_ACCESS_TOKEN=<token-meta>
WHATSAPP_PHONE_NUMBER_ID=<phone-number-id>
NEXT_PUBLIC_API_URL=https://api.tu-dominio.com
SEED_DEMO_DATA=false
```

## Build

```bash
docker compose build
docker compose up -d
```

En Windows:

```powershell
.\scripts\start-dev.ps1
```

Validar Node:

```powershell
.\scripts\check-node.ps1
```

## Operacion

```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose exec backend python -m app.seed
```

## Base de datos

La imagen `pgvector/pgvector:pg16` trae la extension. El backend ejecuta:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Para produccion, reemplazar `Base.metadata.create_all` por migraciones Alembic antes de cambios incompatibles.

## Reverse proxy

Recomendado:

- TLS con Nginx, Caddy, Traefik o balanceador cloud.
- `/api/*` hacia backend.
- resto hacia frontend.
- Timeouts de webhook >= 15 segundos.

## Checklist

- Cambiar secretos.
- Desactivar seed demo.
- Configurar backups PostgreSQL.
- Configurar dominios y CORS.
- Validar webhook WhatsApp desde Meta.
- Configurar monitoreo y alertas.
- Ejecutar pruebas antes de promover imagen.

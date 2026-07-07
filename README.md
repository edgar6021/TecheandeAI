# Techeande TelcoBot AI

Plataforma omnicanal de atencion al cliente para empresas de telecomunicaciones. Incluye un dashboard administrativo en Next.js, un webchat para clientes, backend FastAPI, autenticacion JWT, tickets, clientes, conversaciones, auditoria, integracion opcional con OpenAI y webhook para WhatsApp Cloud API.

La aplicacion esta preparada para correr localmente con Docker y para desplegarse en Vercel como monorepo usando Services: un servicio `frontend` en Next.js y un servicio `backend` en FastAPI, definidos desde el `vercel.json` raiz.

## Contenido

- [Caracteristicas](#caracteristicas)
- [Arquitectura](#arquitectura)
- [Stack tecnico](#stack-tecnico)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Requisitos](#requisitos)
- [Variables de entorno](#variables-de-entorno)
- [Ejecucion local](#ejecucion-local)
- [Despliegue en Vercel](#despliegue-en-vercel)
- [Scripts disponibles](#scripts-disponibles)
- [API principal](#api-principal)
- [Checklist de produccion](#checklist-de-produccion)
- [Documentacion adicional](#documentacion-adicional)

## Caracteristicas

- Dashboard administrativo con metricas, conversaciones, tickets, clientes, base de conocimiento y configuracion del bot.
- Webchat cliente embebible con modo demo cuando el backend no esta disponible.
- Backend FastAPI con rutas REST para autenticacion, administracion, webchat y WhatsApp.
- Autenticacion con JWT y autorizacion por roles (`admin`, `supervisor`, `agent`, `analyst`, `bot`).
- Persistencia en PostgreSQL con soporte pgvector para busqueda semantica.
- Orquestador IA para clasificacion de intenciones telco: soporte tecnico, facturacion, ventas, retencion, seguimiento de tickets, seguridad y consultas generales.
- Guardrails para datos sensibles, acciones que requieren validacion humana y deteccion basica de riesgo.
- Auditoria de acciones sensibles.
- Seed de datos demo para levantar el entorno rapidamente.
- Docker Compose para desarrollo full-stack.
- Configuracion lista para despliegue Vercel por servicio.

## Arquitectura

```text
Cliente / Operador
       |
       v
Frontend Next.js
Dashboard + WebChat
       |
       v
Backend FastAPI
Auth, Admin API, Chat API, WhatsApp Webhook
       |
       v
PostgreSQL + pgvector
Clientes, conversaciones, tickets, conocimiento, auditoria
       |
       v
OpenAI API opcional
Clasificacion, respuestas y embeddings
```

El frontend consume la API definida por `NEXT_PUBLIC_API_URL`. Si esa variable no esta configurada o la API no responde, el dashboard y el webchat usan datos demo para que la interfaz siga siendo navegable.

## Stack tecnico

| Capa | Tecnologia |
| --- | --- |
| Frontend | Next.js 15, React 19, TypeScript, Tailwind CSS, lucide-react |
| Backend | FastAPI, SQLAlchemy 2, Pydantic Settings, python-jose, passlib |
| Base de datos | PostgreSQL 16 + pgvector |
| IA | OpenAI API opcional |
| Canales | Webchat y WhatsApp Cloud API |
| Infra local | Docker Compose |
| Deploy | Vercel para frontend y backend serverless |

## Estructura del repositorio

```text
.
|-- backend/
|   |-- app/
|   |   |-- core/          # Configuracion y seguridad
|   |   |-- db/            # Sesion SQLAlchemy e inicializacion
|   |   |-- routers/       # Auth, admin, chat y WhatsApp
|   |   |-- services/      # IA, RAG, tickets, auditoria y WhatsApp
|   |   |-- main.py        # Entrada FastAPI
|   |   |-- models.py      # Modelos SQLAlchemy
|   |   |-- schemas.py     # Esquemas Pydantic
|   |   `-- seed.py        # Datos demo
|   |-- requirements.txt
|   |-- Dockerfile
|   |-- vercel.json
|   `-- .env.example
|-- frontend/
|   |-- src/
|   |   |-- app/           # App Router de Next.js
|   |   |-- components/    # Dashboard y WebChatWidget
|   |   `-- lib/           # Cliente API y tipos
|   |-- package.json
|   |-- package-lock.json
|   |-- next.config.mjs
|   |-- vercel.json
|   `-- .env.example
|-- docs/                  # Documentacion tecnica ampliada
|-- scripts/               # Helpers PowerShell para Windows
|-- docker-compose.yml
|-- package.json           # Scripts raiz
|-- .env.example
`-- README.md
```

## Requisitos

Para desarrollo local:

- Node.js 22 o superior.
- npm 10 o superior.
- Docker Desktop, si usaras `docker compose`.
- Python 3.11+ si ejecutas el backend sin Docker.
- Una base PostgreSQL con extension `vector` si no usas el servicio Docker incluido.

Para despliegue:

- Cuenta de Vercel.
- Base PostgreSQL administrada con soporte pgvector.
- URL publica del backend para configurar `NEXT_PUBLIC_API_URL` en el frontend.
- Credenciales de OpenAI y Meta WhatsApp solo si se usaran esas integraciones en produccion.

## Variables de entorno

### Frontend

| Variable | Requerida | Descripcion | Ejemplo |
| --- | --- | --- | --- |
| `NEXT_PUBLIC_API_URL` | No para demo, si para API real | URL base del backend FastAPI. Si queda vacia, el frontend usa rutas relativas y cae al modo demo cuando no haya API. | `https://techeande-api.vercel.app` |

Archivo de referencia: `frontend/.env.example`.

### Backend

| Variable | Requerida | Descripcion |
| --- | --- | --- |
| `APP_NAME` | No | Nombre visible del servicio. |
| `ENVIRONMENT` | No | Entorno de ejecucion: `development`, `staging` o `production`. |
| `SECRET_KEY` | Si | Secreto largo para firmar JWT. Cambiar siempre en produccion. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | Duracion de sesiones JWT. |
| `CORS_ORIGINS` | Si | Origenes permitidos separados por coma. Debe incluir el dominio Vercel del frontend. |
| `DATABASE_URL` | Si | Cadena SQLAlchemy para PostgreSQL con psycopg. |
| `SEED_DEMO_DATA` | No | `true` crea datos demo al iniciar. En produccion usar `false` despues de la carga inicial. |
| `OPENAI_API_KEY` | No | Activa respuestas y embeddings con OpenAI. Sin key, la demo usa respuestas deterministicas. |
| `OPENAI_MODEL` | No | Modelo de chat/respuestas. |
| `OPENAI_EMBEDDING_MODEL` | No | Modelo para embeddings RAG. |
| `WHATSAPP_VERIFY_TOKEN` | Si para WhatsApp | Token usado por Meta para verificar el webhook. |
| `WHATSAPP_ACCESS_TOKEN` | Si para WhatsApp | Token de acceso de WhatsApp Cloud API. |
| `WHATSAPP_PHONE_NUMBER_ID` | Si para WhatsApp | ID del numero telefonico en Meta. |
| `WHATSAPP_GRAPH_API_VERSION` | No | Version de Graph API. |

Archivos de referencia:

- `.env.example` para Docker Compose desde la raiz.
- `backend/.env.example` para ejecutar o desplegar solo el backend.

## Ejecucion local

### Opcion recomendada: Docker Compose

Desde la raiz del repositorio:

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Servicios locales:

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:8000`
- Healthcheck: `http://localhost:8000/health`
- PostgreSQL: `localhost:5432`

Credenciales demo:

```text
Email: admin@techeande.demo
Password: Demo12345!
```

### Frontend sin Docker

```powershell
cd frontend
Copy-Item .env.example .env.local
npm ci
npm run dev
```

Si no hay backend disponible, la UI entra en modo demo.

### Backend sin Docker

Requiere PostgreSQL con pgvector activo y `DATABASE_URL` configurado.

```powershell
cd backend
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Despliegue en Vercel

Este repositorio incluye un `vercel.json` raiz preparado para Vercel Services. Con este modo se despliega un solo proyecto Vercel y Vercel enruta internamente:

- `/api/*` hacia el servicio `backend`.
- `/health` hacia el servicio `backend`.
- El resto de rutas hacia el servicio `frontend`.

Referencia oficial: [Vercel Services](https://vercel.com/docs/services).

### 1. Preparar la base de datos

Crear una base PostgreSQL administrada con soporte para pgvector y obtener `DATABASE_URL` en formato SQLAlchemy:

```text
postgresql+psycopg://USER:PASSWORD@HOST:PORT/DB_NAME
```

La base debe permitir:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### 2. Importar el repositorio

En Vercel:

1. Crear un nuevo proyecto desde este repositorio.
2. Mantener la raiz del repositorio como Root Directory.
3. Vercel leera el `vercel.json` raiz y creara los servicios `frontend` y `backend`.

Configuracion incluida:

```json
{
  "services": {
    "frontend": {
      "root": "frontend",
      "framework": "nextjs"
    },
    "backend": {
      "root": "backend",
      "framework": "fastapi",
      "entrypoint": "app.main:app"
    }
  }
}
```

### 3. Configurar variables de entorno

Configurar estas variables en el proyecto Vercel. Si Vercel permite asignarlas por servicio, las variables del backend deben ir al servicio `backend`; `NEXT_PUBLIC_API_URL` pertenece al servicio `frontend`.

Backend:

```text
APP_NAME=Techeande TelcoBot AI
ENVIRONMENT=production
SECRET_KEY=<valor-largo-y-aleatorio>
ACCESS_TOKEN_EXPIRE_MINUTES=720
CORS_ORIGINS=https://<tu-proyecto>.vercel.app
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:PORT/DB_NAME
SEED_DEMO_DATA=false
OPENAI_API_KEY=<opcional>
OPENAI_MODEL=gpt-5.5
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
WHATSAPP_VERIFY_TOKEN=<token-webhook>
WHATSAPP_ACCESS_TOKEN=<opcional>
WHATSAPP_PHONE_NUMBER_ID=<opcional>
WHATSAPP_GRAPH_API_VERSION=v20.0
```

Frontend:

```text
NEXT_PUBLIC_API_URL=
```

Con `NEXT_PUBLIC_API_URL` vacio, el frontend llama a `/api/...` en el mismo dominio y las rewrites del `vercel.json` envian esas peticiones al backend. Si despliegas el backend en otro dominio, usar:

```text
NEXT_PUBLIC_API_URL=https://<tu-backend>.vercel.app
```

### 4. Desplegar y validar

Despues del deploy, validar:

```text
https://<tu-proyecto>.vercel.app/health
https://<tu-proyecto>.vercel.app/
https://<tu-proyecto>.vercel.app/chat
```

Probar login demo:

```text
Email: admin@techeande.demo
Password: Demo12345!
```

### 5. Configurar WhatsApp Cloud API

Webhook de verificacion y recepcion:

```text
https://<tu-proyecto>.vercel.app/api/whatsapp/webhook
```

Usar el mismo valor de `WHATSAPP_VERIFY_TOKEN` configurado en Vercel.

### Alternativa: dos proyectos Vercel

Si tu cuenta o flujo de trabajo no usa Vercel Services, tambien puedes desplegar dos proyectos desde el mismo repositorio:

1. `techeande-backend` con Root Directory `backend`.
2. `techeande-frontend` con Root Directory `frontend`.

En ese modo, configurar en el frontend:

```text
NEXT_PUBLIC_API_URL=https://<tu-backend>.vercel.app
```

Y en el backend:

```text
CORS_ORIGINS=https://<tu-frontend>.vercel.app,https://<tu-dominio-produccion.com>
```

## Scripts disponibles

Desde la raiz:

| Script | Descripcion |
| --- | --- |
| `npm run check:node` | Muestra versiones de Node y npm. |
| `npm run frontend:install` | Instala dependencias del frontend con `npm ci`. |
| `npm run frontend:dev` | Levanta Next.js en modo desarrollo. |
| `npm run frontend:build` | Compila el frontend para produccion. |
| `npm run frontend:lint` | Ejecuta ESLint en el frontend. |
| `npm run docker:up` | Levanta todo el stack con Docker Compose. |
| `npm run docker:down` | Detiene el stack Docker. |

Desde `frontend`:

| Script | Descripcion |
| --- | --- |
| `npm run dev` | Servidor de desarrollo Next.js. |
| `npm run build` | Build de produccion. |
| `npm run start` | Servidor Next.js para build local. |
| `npm run lint` | Lint con reglas Next.js y TypeScript. |

## API principal

| Metodo | Ruta | Descripcion |
| --- | --- | --- |
| `GET` | `/health` | Estado del backend. |
| `POST` | `/api/auth/login` | Login y emision de JWT. |
| `GET` | `/api/auth/me` | Usuario autenticado. |
| `GET` | `/api/admin/metrics` | Metricas operativas. |
| `GET` | `/api/admin/conversations` | Conversaciones recientes. |
| `GET` | `/api/admin/conversations/{id}/messages` | Historial de mensajes. |
| `GET` | `/api/admin/customers` | Clientes con datos sensibles enmascarados. |
| `GET` | `/api/admin/tickets` | Tickets. |
| `POST` | `/api/admin/tickets` | Crear ticket. |
| `GET` | `/api/admin/knowledge` | Documentos de conocimiento. |
| `POST` | `/api/admin/knowledge` | Crear documento y chunks RAG. |
| `GET` | `/api/admin/bot-config` | Configuracion del bot. |
| `PUT` | `/api/admin/bot-config/{key}` | Actualizar configuracion. |
| `GET` | `/api/admin/audit-logs` | Auditoria. |
| `POST` | `/api/chat/web/message` | Mensaje desde webchat. |
| `GET` | `/api/whatsapp/webhook` | Verificacion Meta WhatsApp. |
| `POST` | `/api/whatsapp/webhook` | Recepcion de mensajes WhatsApp. |

## Checklist de produccion

- Cambiar `SECRET_KEY` por un valor largo y aleatorio.
- Usar `ENVIRONMENT=production`.
- Configurar `CORS_ORIGINS` con dominios reales, sin comodines.
- Configurar `DATABASE_URL` de una base administrada con backups.
- Confirmar soporte pgvector en la base.
- Ejecutar seed demo solo si se necesitan datos iniciales; luego usar `SEED_DEMO_DATA=false`.
- Configurar `NEXT_PUBLIC_API_URL` con la URL publica del backend.
- Validar `/health` despues del deploy backend.
- Probar login, carga de metricas y envio de mensaje webchat.
- Configurar dominios personalizados si aplica.
- Configurar WhatsApp Cloud API solo con tokens de produccion.
- Rotar tokens y secretos antes de compartir el repositorio.
- Activar monitoreo, logs y alertas en Vercel y en el proveedor de base de datos.
- Evaluar migraciones con Alembic antes de cambios incompatibles de esquema.

## Seguridad y datos sensibles

- Los telefonos y correos se enmascaran en endpoints administrativos donde corresponde.
- Operaciones sensibles generan auditoria.
- Acciones como pagos, cancelaciones, descuentos y cambios de plan deben pasar por validacion humana.
- No subir `.env`, `.vercel/`, claves privadas ni tokens reales al repositorio.
- Para produccion, usar usuarios reales, politicas de rotacion de secretos y backups automatizados.

## Documentacion adicional

- `docs/ARCHITECTURE.md`: arquitectura y flujo funcional.
- `docs/API.md`: detalle de contratos API.
- `docs/DATABASE.md`: modelo de datos y persistencia.
- `docs/DEPLOYMENT.md`: despliegue Docker y operacion.
- `docs/SECURITY.md`: notas de seguridad.
- `docs/WHATSAPP_FLOW.md`: flujo de WhatsApp.
- `docs/CONVERSATION_MODEL.md`: modelo conversacional.

## Licencia

Este proyecto se distribuye bajo la licencia incluida en `LICENSE`.

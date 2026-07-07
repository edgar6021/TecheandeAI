# Techeande TelcoBot AI

<p align="center">
  <strong>Plataforma omnicanal de atencion al cliente para telecomunicaciones con dashboard administrativo, webchat, FastAPI, PostgreSQL + pgvector e integracion opcional con OpenAI y WhatsApp Cloud API.</strong>
</p>

<p align="center">
  <img alt="Next.js" src="https://img.shields.io/badge/Next.js-15-black?style=for-the-badge&logo=nextdotjs">
  <img alt="React" src="https://img.shields.io/badge/React-19-149eca?style=for-the-badge&logo=react&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL%20%2B%20pgvector-16-4169e1?style=for-the-badge&logo=postgresql&logoColor=white">
  <img alt="Vercel" src="https://img.shields.io/badge/Vercel-ready-black?style=for-the-badge&logo=vercel">
</p>

![Dashboard de Techeande TelcoBot AI](Images/TelcoBot.PNG)

## Resumen

Techeande TelcoBot AI es una aplicacion full-stack para gestionar conversaciones de clientes telco desde webchat y WhatsApp. El sistema combina un panel operativo para agentes y supervisores, una API backend segura, persistencia transaccional, base de conocimiento con soporte RAG y automatizacion con IA cuando se configura `OPENAI_API_KEY`.

El proyecto esta preparado para desarrollo local con Docker Compose y despliegue en Vercel como monorepo usando Services: `frontend` en Next.js y `backend` en FastAPI.

## Tabla de Contenido

- [Caracteristicas](#caracteristicas)
- [Stack Tecnico](#stack-tecnico)
- [Arquitectura](#arquitectura)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Requisitos](#requisitos)
- [Inicio Rapido](#inicio-rapido)
- [Variables de Entorno](#variables-de-entorno)
- [Despliegue en Vercel](#despliegue-en-vercel)
- [Scripts](#scripts)
- [API Principal](#api-principal)
- [Seguridad](#seguridad)
- [Checklist de Produccion](#checklist-de-produccion)
- [Documentacion](#documentacion)

## Caracteristicas

- Dashboard administrativo con metricas, conversaciones, tickets, clientes, base de conocimiento y configuracion del bot.
- Webchat cliente con experiencia demo si el backend no esta disponible.
- Backend FastAPI con endpoints REST para autenticacion, administracion, chat web y WhatsApp.
- Autenticacion JWT y autorizacion basada en roles.
- Persistencia en PostgreSQL con extension pgvector para busqueda semantica.
- Orquestador IA para clasificar intenciones telco: facturacion, soporte tecnico, ventas, retencion, tickets, seguridad y consultas generales.
- Guardrails para informacion sensible y acciones que requieren validacion humana.
- Auditoria de acciones operativas y cambios relevantes.
- Integracion opcional con OpenAI para respuestas y embeddings.
- Webhook listo para WhatsApp Cloud API.
- Docker Compose para desarrollo full-stack.
- Configuracion preparada para Vercel Services y despliegue alternativo por proyectos separados.

## Stack Tecnico

| Capa | Tecnologia |
| --- | --- |
| Frontend | Next.js 15, React 19, TypeScript, Tailwind CSS, lucide-react |
| Backend | FastAPI, SQLAlchemy 2, Pydantic Settings, python-jose, passlib |
| Base de datos | PostgreSQL 16 + pgvector |
| IA | OpenAI API opcional |
| Canales | Webchat y WhatsApp Cloud API |
| Desarrollo local | Docker Compose |
| Deploy | Vercel Services |

## Arquitectura

```text
Usuario / Agente
      |
      v
Frontend Next.js
Dashboard administrativo + Webchat
      |
      v
Backend FastAPI
Auth, Admin API, Chat API, WhatsApp Webhook
      |
      v
PostgreSQL + pgvector
Clientes, conversaciones, mensajes, tickets, conocimiento, auditoria
      |
      v
OpenAI API opcional
Clasificacion, generacion de respuesta y embeddings
```

Flujo general:

1. El cliente escribe por webchat o WhatsApp.
2. El backend crea o reutiliza una conversacion.
3. El mensaje se persiste como entrada del cliente.
4. El orquestador clasifica la intencion y aplica guardrails.
5. Si corresponde, consulta clientes, tickets, planes o base de conocimiento.
6. El bot responde o deriva a humano cuando hay riesgo o accion sensible.
7. El dashboard muestra cola, metricas, conversaciones y tickets.

## Estructura del Proyecto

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
|-- Images/                # Capturas del producto
|-- scripts/               # Helpers PowerShell
|-- docker-compose.yml
|-- package.json           # Scripts raiz
|-- vercel.json            # Vercel Services
|-- .env.example
`-- README.md
```

## Requisitos

### Desarrollo local

- Node.js 22 o superior.
- npm 10 o superior.
- Docker Desktop para ejecutar el stack completo.
- Python 3.11+ si ejecutas el backend sin Docker.
- PostgreSQL con extension `vector` si no usas Docker Compose.

### Produccion

- Cuenta de Vercel.
- Base PostgreSQL administrada con soporte pgvector.
- Secretos de produccion para JWT, OpenAI y WhatsApp si aplica.
- Dominio o URL final para configurar CORS.

## Inicio Rapido

### Opcion recomendada: Docker Compose

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Servicios locales:

| Servicio | URL |
| --- | --- |
| Frontend | `http://localhost:3000` |
| Backend | `http://localhost:8000` |
| Healthcheck | `http://localhost:8000/health` |
| PostgreSQL | `localhost:5432` |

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

Si la API no esta disponible, la interfaz usa datos demo para mantener navegable el panel.

### Backend sin Docker

```powershell
cd backend
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## Variables de Entorno

### Frontend

| Variable | Requerida | Descripcion |
| --- | --- | --- |
| `NEXT_PUBLIC_API_URL` | No para demo, si para backend externo | URL base del backend. Si queda vacia, el frontend llama a `/api` en el mismo dominio. |

Ejemplo:

```text
NEXT_PUBLIC_API_URL=http://localhost:8000
```

### Backend

| Variable | Requerida | Descripcion |
| --- | --- | --- |
| `APP_NAME` | No | Nombre del servicio. |
| `ENVIRONMENT` | No | Entorno de ejecucion. Usar `production` en despliegue real. |
| `SECRET_KEY` | Si | Secreto para firmar tokens JWT. Debe ser largo y privado. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | Duracion de sesiones. |
| `CORS_ORIGINS` | Si | Origenes permitidos separados por coma. |
| `DATABASE_URL` | Si | Cadena SQLAlchemy para PostgreSQL con psycopg. |
| `SEED_DEMO_DATA` | No | Crea datos demo al iniciar si esta en `true`. |
| `OPENAI_API_KEY` | No | Activa respuestas IA y embeddings. |
| `OPENAI_MODEL` | No | Modelo usado por el orquestador IA. |
| `OPENAI_EMBEDDING_MODEL` | No | Modelo usado para embeddings RAG. |
| `WHATSAPP_VERIFY_TOKEN` | Si para WhatsApp | Token de verificacion del webhook. |
| `WHATSAPP_ACCESS_TOKEN` | Si para WhatsApp | Token de WhatsApp Cloud API. |
| `WHATSAPP_PHONE_NUMBER_ID` | Si para WhatsApp | ID del numero de WhatsApp en Meta. |
| `WHATSAPP_GRAPH_API_VERSION` | No | Version de Graph API. |

Ejemplo:

```text
APP_NAME=Techeande TelcoBot AI
ENVIRONMENT=production
SECRET_KEY=<valor-largo-y-aleatorio>
ACCESS_TOKEN_EXPIRE_MINUTES=720
CORS_ORIGINS=https://<tu-dominio>.vercel.app
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@HOST:PORT/DB_NAME
SEED_DEMO_DATA=false
OPENAI_API_KEY=
OPENAI_MODEL=gpt-5.5
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
WHATSAPP_VERIFY_TOKEN=<token-webhook>
WHATSAPP_ACCESS_TOKEN=
WHATSAPP_PHONE_NUMBER_ID=
WHATSAPP_GRAPH_API_VERSION=v20.0
```

## Despliegue en Vercel

El repositorio incluye un `vercel.json` raiz con dos servicios:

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

Rutas configuradas:

| Ruta publica | Servicio |
| --- | --- |
| `/api/*` | `backend` |
| `/health` | `backend` |
| `/*` | `frontend` |

### Pasos

1. Crear una base PostgreSQL administrada con soporte pgvector.
2. Importar el repositorio en Vercel.
3. Mantener la raiz del repositorio como Root Directory.
4. Configurar variables de entorno.
5. Desplegar.
6. Validar `https://<tu-proyecto>.vercel.app/health`.
7. Probar login y webchat.

Para Vercel Services en un solo dominio, puedes dejar:

```text
NEXT_PUBLIC_API_URL=
```

Asi el frontend llama a `/api/...` y Vercel enruta esas peticiones al backend. Si despliegas backend y frontend como proyectos separados, usa:

```text
NEXT_PUBLIC_API_URL=https://<tu-backend>.vercel.app
CORS_ORIGINS=https://<tu-frontend>.vercel.app
```

Webhook de WhatsApp:

```text
https://<tu-proyecto>.vercel.app/api/whatsapp/webhook
```

## Scripts

Desde la raiz:

| Comando | Descripcion |
| --- | --- |
| `npm run check:node` | Muestra versiones de Node y npm. |
| `npm run frontend:install` | Instala dependencias del frontend con `npm ci`. |
| `npm run frontend:dev` | Levanta Next.js en desarrollo. |
| `npm run frontend:build` | Compila el frontend para produccion. |
| `npm run frontend:lint` | Ejecuta ESLint en el frontend. |
| `npm run docker:up` | Levanta todo el stack con Docker Compose. |
| `npm run docker:down` | Detiene el stack Docker. |

Desde `frontend`:

| Comando | Descripcion |
| --- | --- |
| `npm run dev` | Servidor de desarrollo Next.js. |
| `npm run build` | Build de produccion. |
| `npm run start` | Servidor Next.js para build local. |
| `npm run lint` | Lint con reglas Next.js y TypeScript. |

## API Principal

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
| `GET` | `/api/whatsapp/webhook` | Verificacion de webhook de WhatsApp. |
| `POST` | `/api/whatsapp/webhook` | Recepcion de mensajes de WhatsApp. |

## Seguridad

- No subir `.env`, `.vercel/`, tokens reales ni claves privadas al repositorio.
- Cambiar `SECRET_KEY` antes de publicar el backend.
- Limitar `CORS_ORIGINS` a dominios reales.
- Usar `SEED_DEMO_DATA=false` en produccion despues de crear datos iniciales.
- Enmascarar y proteger datos sensibles de clientes.
- Mantener auditoria activa para acciones administrativas.
- Rotar credenciales de OpenAI, WhatsApp y base de datos periodicamente.
- Configurar backups automaticos en PostgreSQL.

## Checklist de Produccion

- [ ] Base PostgreSQL administrada creada.
- [ ] Extension `vector` disponible.
- [ ] `DATABASE_URL` configurada.
- [ ] `SECRET_KEY` reemplazada por un valor seguro.
- [ ] `ENVIRONMENT=production`.
- [ ] `CORS_ORIGINS` configurado con el dominio final.
- [ ] `SEED_DEMO_DATA=false` despues de la carga inicial.
- [ ] `NEXT_PUBLIC_API_URL` definido segun el modo de despliegue.
- [ ] `/health` validado en produccion.
- [ ] Login y webchat probados.
- [ ] WhatsApp webhook validado en Meta si aplica.
- [ ] Backups, logs y monitoreo activos.

## Documentacion

| Archivo | Contenido |
| --- | --- |
| `docs/ARCHITECTURE.md` | Arquitectura y flujo funcional. |
| `docs/API.md` | Contratos API. |
| `docs/DATABASE.md` | Modelo de datos y persistencia. |
| `docs/DEPLOYMENT.md` | Despliegue y operacion. |
| `docs/SECURITY.md` | Consideraciones de seguridad. |
| `docs/WHATSAPP_FLOW.md` | Flujo WhatsApp Cloud API. |
| `docs/CONVERSATION_MODEL.md` | Modelo conversacional. |

## Licencia

Este proyecto se distribuye bajo la licencia incluida en [LICENSE](LICENSE).

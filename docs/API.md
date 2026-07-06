# APIs REST

Base URL local: `http://localhost:8000`

## Auth

### POST `/api/auth/login`

```json
{
  "email": "admin@techeande.demo",
  "password": "Demo12345!"
}
```

Respuesta: JWT bearer y usuario.

### GET `/api/auth/me`

Requiere `Authorization: Bearer <token>`.

## Chat web publico

### POST `/api/chat/web/message`

```json
{
  "content": "Mi internet esta lento",
  "customer_name": "Cliente Demo",
  "phone": "+59170010001",
  "verification_last4": "1234"
}
```

Respuesta:

```json
{
  "conversation_id": "uuid",
  "message": {},
  "intent": "technical_support",
  "handoff_required": false,
  "ticket_id": null,
  "suggested_actions": []
}
```

## WhatsApp

### GET `/api/whatsapp/webhook`

Usado por Meta para verificar:

- `hub.mode`
- `hub.verify_token`
- `hub.challenge`

### POST `/api/whatsapp/webhook`

Recibe payload de WhatsApp Cloud API, extrae mensajes de texto, responde y persiste conversacion.

## Admin

Todos requieren JWT.

- GET `/api/admin/metrics`
- GET `/api/admin/conversations`
- GET `/api/admin/conversations/{id}/messages`
- PATCH `/api/admin/conversations/{id}/assign`
- GET `/api/admin/customers`
- GET `/api/admin/plans`
- GET `/api/admin/tickets`
- POST `/api/admin/tickets`
- PATCH `/api/admin/tickets/{id}`
- GET `/api/admin/knowledge`
- POST `/api/admin/knowledge`
- GET `/api/admin/bot-config`
- PUT `/api/admin/bot-config/{key}`
- GET `/api/admin/audit-logs`

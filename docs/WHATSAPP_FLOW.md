# Flujo WhatsApp webhook

## Configuracion

Variables:

- `WHATSAPP_VERIFY_TOKEN`
- `WHATSAPP_ACCESS_TOKEN`
- `WHATSAPP_PHONE_NUMBER_ID`
- `WHATSAPP_GRAPH_API_VERSION`

Endpoint publico:

```text
GET  /api/whatsapp/webhook
POST /api/whatsapp/webhook
```

## Verificacion

1. Meta llama `GET /api/whatsapp/webhook`.
2. Backend compara `hub.verify_token` con `WHATSAPP_VERIFY_TOKEN`.
3. Si coincide, responde `hub.challenge` como texto plano.
4. Si no coincide, responde `403`.

## Recepcion de mensajes

1. Meta envia payload a `POST /api/whatsapp/webhook`.
2. `extract_whatsapp_messages` obtiene `from`, `text.body` y `message_id`.
3. Backend crea o reutiliza cliente por telefono.
4. Backend crea o reutiliza conversacion WhatsApp abierta.
5. Guarda mensaje entrante.
6. Orquestador responde.
7. Guarda mensaje del bot.
8. Si hay credenciales, envia respuesta por Graph API.
9. Devuelve `{"status": "EVENT_RECEIVED"}`.

## Produccion

- Exponer backend con HTTPS.
- Configurar webhook en Meta Developers.
- Validar firma del request si se agrega `APP_SECRET`.
- Activar logs de auditoria para eventos de alto riesgo.
- Manejar plantillas aprobadas para mensajes iniciados por la empresa.

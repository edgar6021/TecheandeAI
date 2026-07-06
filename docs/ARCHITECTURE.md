# Arquitectura del sistema

## Componentes

1. **Frontend Next.js**
   - Dashboard administrativo.
   - Webchat embebible.
   - Cliente API con fallback a datos demo.

2. **Backend FastAPI**
   - Autenticacion JWT.
   - Autorizacion por roles.
   - APIs admin, chat web y WhatsApp webhook.
   - Orquestador de agentes telco.
   - Auditoria de acciones sensibles.

3. **PostgreSQL + pgvector**
   - Persistencia transaccional.
   - Chunks de conocimiento con embeddings.
   - Datos de clientes, conversaciones y tickets.

4. **OpenAI API**
   - La demo funciona sin API key.
   - Con `OPENAI_API_KEY`, el orquestador llama `client.responses.create`.
   - Los embeddings se generan al crear documentos si hay API key.

5. **WhatsApp Cloud API**
   - Verificacion de webhook por token.
   - Recepcion de mensajes.
   - Respuesta por Graph API cuando hay credenciales.

## Flujo principal

1. Cliente escribe por webchat o WhatsApp.
2. Backend crea o reutiliza conversacion.
3. Mensaje se persiste como `customer`.
4. Orquestador clasifica intent: `billing`, `technical_support`, `sales`, `retention`, `ticket_tracking`, `general` o `security`.
5. Se consultan planes y documentos internos.
6. Se aplica guardrail:
   - Datos sensibles requieren cliente validado.
   - Pagos, cancelaciones, descuentos y cambios de plan requieren humano.
   - Prompt injection deriva a humano.
7. Se persiste respuesta `bot`.
8. Dashboard muestra cola, metricas y tickets.

## RAG

Cuando `OPENAI_API_KEY` esta configurado, los documentos nuevos generan embeddings con `OPENAI_EMBEDDING_MODEL` y la busqueda ordena chunks por distancia coseno en `pgvector`. Si no hay API key, el sistema mantiene una busqueda textual deterministica para que la demo funcione sin servicios externos.

## Roles

- `admin`: configuracion, auditoria, tickets, clientes, conversaciones.
- `supervisor`: operacion, configuracion y auditoria.
- `agent`: conversaciones, clientes y tickets.
- `analyst`: metricas y conocimiento.
- `bot`: reservado para automatizaciones internas.

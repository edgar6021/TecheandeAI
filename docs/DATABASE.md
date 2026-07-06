# Esquema de base de datos

## Tablas principales

### tenants
- `id`, `name`, `slug`, `created_at`

### users
- `id`, `tenant_id`, `email`, `full_name`, `hashed_password`, `role`, `is_active`, `created_at`
- Roles: `admin`, `supervisor`, `agent`, `analyst`, `bot`

### customers
- `id`, `tenant_id`, `external_id`, `full_name`, `phone`, `email`
- `document_last4`, `plan_name`, `billing_status`, `balance_cents`
- `verified_at`, `created_at`

### conversations
- `id`, `tenant_id`, `customer_id`, `channel`, `status`
- `assigned_user_id`, `intent`, `risk_level`, `last_message_at`, `created_at`
- Canales: `webchat`, `whatsapp`, `admin`
- Estados: `open`, `waiting_human`, `assigned`, `closed`

### messages
- `id`, `conversation_id`, `sender_type`, `content`, `message_metadata`, `created_at`
- Sender: `customer`, `bot`, `agent`, `system`

### tickets
- `id`, `tenant_id`, `customer_id`, `conversation_id`, `code`
- `category`, `priority`, `status`, `subject`, `description`
- `assigned_user_id`, `created_at`, `updated_at`

### knowledge_documents
- `id`, `tenant_id`, `title`, `source_type`, `created_at`

### knowledge_chunks
- `id`, `tenant_id`, `document_id`, `content`, `embedding vector(1536)`, `created_at`
- Requiere extension `vector`.

### bot_configs
- `id`, `tenant_id`, `key`, `value`, `updated_at`

### audit_logs
- `id`, `tenant_id`, `actor_user_id`, `action`, `resource_type`, `resource_id`
- `metadata`, `ip_address`, `created_at`

## Datos simulados

El seed crea:

- Tenant `techeande-demo`.
- 4 usuarios demo.
- Planes `Fibra Hogar 100`, `Fibra Hogar 300`, `Fibra Max 600`, `PyME Pro 800`.
- Clientes simulados con estado de facturacion.
- Documentos de FAQ, politicas y soporte.
- Conversacion y ticket inicial.

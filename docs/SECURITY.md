# Seguridad

## Implementado

- JWT con expiracion configurable.
- Roles: admin, supervisor, agent, analyst, bot.
- Hash de passwords con bcrypt.
- Auditoria para login, asignacion, creacion/actualizacion de tickets, conocimiento y configuracion.
- PII en clientes enmascarada en listados.
- Saldos solo se muestran cuando el cliente esta validado.
- Acciones sensibles derivan a humano.
- Prompt injection detectado por señales y marcado como riesgo alto.

## Reglas de datos sensibles

- No mostrar saldos, deuda o estado detallado sin `verified_at`.
- No exponer documento completo; solo `document_last4` interno.
- En dashboard, telefonos y correos se muestran enmascarados.
- Logs no deben contener tokens, passwords ni secretos.

## Acciones con validacion humana

- Cancelaciones.
- Pagos.
- Cambios de plan.
- Descuentos.
- Devoluciones o ajustes de factura.

## Recomendado para produccion

- Rotar `SECRET_KEY`.
- Usar gestor de secretos.
- Activar HTTPS estricto.
- Agregar rate limiting.
- Validar firma de WhatsApp.
- Agregar politicas de retencion de logs.
- Agregar cifrado de campos sensibles si aplica normativa local.
- Separar tenants por politicas de acceso y monitoreo.
- Agregar pruebas de prompt injection y jailbreak en CI.

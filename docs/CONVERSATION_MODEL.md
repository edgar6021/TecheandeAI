# Modelo de conversacion del bot

## Estados

- `open`: conversacion automatizada o en cola normal.
- `waiting_human`: requiere validacion o transferencia.
- `assigned`: tomada por un asesor.
- `closed`: finalizada.

## Clasificacion de intencion

El orquestador usa reglas deterministicas y, si hay API key, respuesta generada con contexto confiable.

- `billing`: facturas, saldo, deuda, cobros y pagos.
- `technical_support`: internet lento, router, WiFi, cortes, señal.
- `sales`: planes, precios, contratacion, recomendacion.
- `retention`: baja, cancelacion, competencia, descuentos.
- `ticket_tracking`: reclamos, tickets y seguimiento.
- `security`: prompt injection o intento de revelar instrucciones.
- `general`: consulta no clasificada.

## Agentes

### Agente de facturacion
- No muestra saldo si el cliente no esta validado.
- No procesa pagos.
- Deriva pagos o ajustes a humano.

### Agente de soporte tecnico
- Guia diagnostico inicial.
- Crea ticket si detecta falla grave o falta de servicio.

### Agente de ventas
- Recomienda planes usando contexto de planes activos.
- Puede registrar lead; la contratacion final queda en humano.

### Agente de retencion
- Registra riesgo.
- Siempre deriva descuentos, baja y cambios a humano.

### Agente de seguridad
- Bloquea prompt injection.
- Marca conversacion como `waiting_human` con riesgo `high`.

## Validacion humana obligatoria

Estas acciones nunca se ejecutan automaticamente:

- Cancelaciones.
- Pagos.
- Cambios de plan.
- Descuentos.
- Ajustes contractuales.

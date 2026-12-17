-- Migración 03: folios consecutivos y protecciones para compras e inventario.
-- Se puede ejecutar más de una vez sin problema.
begin;

-- Folios consecutivos por tipo de documento
create sequence if not exists seq_oc;
create sequence if not exists seq_ov;
create sequence if not exists seq_cotizacion;
create sequence if not exists seq_factura;
create sequence if not exists seq_remision;
create sequence if not exists seq_asiento;

-- Un producto solo puede tener UNA requisición pendiente a la vez
create unique index if not exists ux_requisicion_pendiente
  on requisicion (producto_id) where estado = 'pendiente';

-- Un producto solo puede tener UNA alerta abierta de cada tipo
create unique index if not exists ux_alerta_abierta
  on alerta (producto_id, tipo) where not atendida;

commit;

-- Migración 05: desglose de nómina y vista de consulta.
-- Se puede ejecutar más de una vez sin problema.
begin;

alter table nomina add column if not exists sueldo numeric(14,2) not null default 0 check (sueldo >= 0);
alter table nomina add column if not exists comisiones numeric(14,2) not null default 0 check (comisiones >= 0);
alter table nomina add column if not exists descuento_faltas numeric(14,2) not null default 0 check (descuento_faltas >= 0);
alter table nomina add column if not exists retenciones numeric(14,2) not null default 0 check (retenciones >= 0);

create or replace view v_nomina with (security_invoker = true) as
  select n.id, n.empleado_id, e.nombre as empleado, e.puesto, n.periodo, n.sueldo, n.comisiones,
         n.descuento_faltas, n.retenciones, n.total as neto, n.asiento_id
  from nomina n join empleado e on e.id = n.empleado_id;

commit;

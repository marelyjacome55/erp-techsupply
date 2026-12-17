-- Migración 04: ventas, contabilidad y cuentas por pagar.
-- Se puede ejecutar más de una vez sin problema.
begin;

-- Ventas: de qué almacén sale cada línea y cuánto costaba al venderla (para el costo de ventas)
alter table detalle_ov add column if not exists almacen_id uuid references almacen;
alter table detalle_ov add column if not exists costo_unitario numeric(14,2) not null default 0 check (costo_unitario >= 0);

-- Una orden de venta tiene una sola factura y un solo envío
create unique index if not exists ux_factura_orden on factura (orden_venta_id);
create unique index if not exists ux_envio_orden on envio (orden_venta_id);

-- Cuentas por pagar: se crean solas al recibir mercancía
create table if not exists cuenta_pagar (
  id uuid primary key default gen_random_uuid(),
  proveedor_id uuid not null references proveedor,
  recepcion_id uuid not null unique references recepcion,
  folio text not null,
  fecha date not null default current_date,
  vencimiento date not null,
  monto numeric(14,2) not null check (monto >= 0),
  pagado numeric(14,2) not null default 0 check (pagado >= 0)
);
create table if not exists pago_proveedor (
  id uuid primary key default gen_random_uuid(),
  cuenta_pagar_id uuid not null references cuenta_pagar,
  monto numeric(14,2) not null check (monto > 0),
  fecha date not null default current_date,
  medio text not null check (medio in ('efectivo','transferencia','tarjeta'))
);

-- Vistas de consulta (con el saldo ya calculado)
create or replace view v_factura with (security_invoker = true) as
  select f.id, f.folio, f.orden_venta_id, o.folio as orden_folio, o.cliente_id, c.nombre as cliente,
         f.fecha, f.subtotal, f.impuestos, f.total,
         coalesce(p.pagado, 0) as pagado, f.total - coalesce(p.pagado, 0) as saldo,
         (f.total - coalesce(p.pagado, 0)) <= 0 as pagada
  from factura f
  join orden_venta o on o.id = f.orden_venta_id
  join cliente c on c.id = o.cliente_id
  left join (select factura_id, sum(monto) as pagado from pago group by factura_id) p on p.factura_id = f.id;

create or replace view v_cuenta_pagar with (security_invoker = true) as
  select cp.id, cp.proveedor_id, pr.nombre as proveedor, cp.recepcion_id, cp.folio, cp.fecha, cp.vencimiento,
         cp.monto, cp.pagado, cp.monto - cp.pagado as saldo,
         (cp.monto - cp.pagado > 0 and cp.vencimiento < current_date) as vencida
  from cuenta_pagar cp join proveedor pr on pr.id = cp.proveedor_id;

-- Auditoría y RLS en las tablas nuevas (igual que en el resto)
do $$
declare t text;
begin
  foreach t in array array['cuenta_pagar', 'pago_proveedor'] loop
    execute format('alter table public.%I enable row level security', t);
    if not exists (select 1 from pg_trigger where tgname = 'trg_aud' and tgrelid = ('public.' || t)::regclass) then
      execute format('create trigger trg_aud after insert or update or delete on public.%I for each row execute function public.fn_auditar()', t);
    end if;
  end loop;
end $$;

commit;

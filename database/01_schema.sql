-- ERP TechSupply Solutions - esquema para Supabase (PostgreSQL, 3FN, UUID)
-- Se ejecuta UNA vez en un proyecto vacío.
BEGIN;

-- ===== seguridad (las contraseñas las guarda Supabase Auth) =====
CREATE TABLE departamento (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), nombre text NOT NULL UNIQUE, descripcion text);
CREATE TABLE empleado (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), nombre text NOT NULL, puesto text NOT NULL,
  departamento_id uuid NOT NULL REFERENCES departamento, salario numeric(14,2) NOT NULL CHECK (salario>=0),
  fecha_contrato date NOT NULL DEFAULT current_date, datos_personales text, activo boolean NOT NULL DEFAULT true);
CREATE TABLE usuario (id uuid PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE, email text NOT NULL UNIQUE,
  nombre text NOT NULL, empleado_id uuid UNIQUE REFERENCES empleado, activo boolean NOT NULL DEFAULT true);
CREATE TABLE rol (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), nombre text NOT NULL UNIQUE);
CREATE TABLE permiso (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), recurso text NOT NULL, accion text NOT NULL, UNIQUE(recurso,accion));
CREATE TABLE usuario_rol (id uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
  usuario_id uuid REFERENCES usuario ON DELETE CASCADE, rol_id uuid REFERENCES rol, PRIMARY KEY(usuario_id,rol_id));
CREATE TABLE rol_permiso (id uuid NOT NULL UNIQUE DEFAULT gen_random_uuid(),
  rol_id uuid REFERENCES rol ON DELETE CASCADE, permiso_id uuid REFERENCES permiso, PRIMARY KEY(rol_id,permiso_id));
CREATE TABLE auditoria (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), tabla_origen text NOT NULL, registro_id uuid NOT NULL,
  usuario_id uuid, accion text NOT NULL, fecha timestamptz NOT NULL DEFAULT now(), valores_anteriores jsonb, valores_nuevos jsonb);

-- ===== maestra =====
CREATE TABLE proveedor (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), nombre text NOT NULL UNIQUE, contacto text, direccion text,
  condiciones_pago text, evaluacion int CHECK (evaluacion BETWEEN 1 AND 5), activo boolean NOT NULL DEFAULT true);
CREATE TABLE producto (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), sku text NOT NULL UNIQUE, codigo_barras text UNIQUE,
  nombre text NOT NULL, categoria text NOT NULL, linea text NOT NULL, proveedor_id uuid REFERENCES proveedor,
  precio numeric(14,2) NOT NULL CHECK (precio>=0), costo numeric(14,2) NOT NULL CHECK (costo>=0),
  punto_reorden int NOT NULL DEFAULT 0 CHECK (punto_reorden>=0), activo boolean NOT NULL DEFAULT true);
CREATE TABLE historial_precio (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), proveedor_id uuid NOT NULL REFERENCES proveedor,
  producto_id uuid NOT NULL REFERENCES producto, precio numeric(14,2) NOT NULL CHECK (precio>=0), fecha date NOT NULL DEFAULT current_date);
CREATE TABLE almacen (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), codigo text NOT NULL UNIQUE, ubicacion text NOT NULL, capacidad int CHECK (capacidad>0));
CREATE TABLE ruta_entrega (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), nombre text NOT NULL UNIQUE, transportista text);
CREATE TABLE cliente (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), nombre text NOT NULL, contacto text, direccion text,
  limite_credito numeric(14,2) NOT NULL DEFAULT 0 CHECK (limite_credito>=0), zona_entrega text,
  ruta_id uuid REFERENCES ruta_entrega, activo boolean NOT NULL DEFAULT true);

-- ===== compras =====
CREATE TABLE requisicion (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), fecha date NOT NULL DEFAULT current_date,
  producto_id uuid NOT NULL REFERENCES producto, cantidad_sugerida int NOT NULL CHECK (cantidad_sugerida>0),
  estado text NOT NULL DEFAULT 'pendiente' CHECK (estado IN ('pendiente','ordenada','cancelada')));
CREATE TABLE orden_compra (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), folio text NOT NULL UNIQUE,
  proveedor_id uuid NOT NULL REFERENCES proveedor, requisicion_id uuid REFERENCES requisicion, fecha date NOT NULL DEFAULT current_date,
  estado text NOT NULL DEFAULT 'emitida' CHECK (estado IN ('emitida','aprobada','parcial','recibida','cancelada')));
CREATE TABLE detalle_oc (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), orden_compra_id uuid NOT NULL REFERENCES orden_compra ON DELETE CASCADE,
  producto_id uuid NOT NULL REFERENCES producto, cantidad int NOT NULL CHECK (cantidad>0),
  precio_unitario numeric(14,2) NOT NULL CHECK (precio_unitario>=0), UNIQUE(orden_compra_id,producto_id));
CREATE TABLE recepcion (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), orden_compra_id uuid NOT NULL REFERENCES orden_compra,
  almacen_id uuid NOT NULL REFERENCES almacen, fecha timestamptz NOT NULL DEFAULT now(),
  estado text NOT NULL DEFAULT 'conforme' CHECK (estado IN ('conforme','con_diferencias')), observaciones text);
CREATE TABLE detalle_recepcion (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), recepcion_id uuid NOT NULL REFERENCES recepcion ON DELETE CASCADE,
  detalle_oc_id uuid NOT NULL REFERENCES detalle_oc, cantidad_recibida int NOT NULL CHECK (cantidad_recibida>=0),
  estado_item text NOT NULL DEFAULT 'bueno' CHECK (estado_item IN ('bueno','danado','precio_distinto')));
CREATE TABLE devolucion_compra (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), detalle_recepcion_id uuid NOT NULL REFERENCES detalle_recepcion,
  cantidad int NOT NULL CHECK (cantidad>0), motivo text NOT NULL, fecha date NOT NULL DEFAULT current_date);

-- ===== inventario =====
CREATE TABLE stock (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), producto_id uuid NOT NULL REFERENCES producto,
  almacen_id uuid NOT NULL REFERENCES almacen, cantidad int NOT NULL DEFAULT 0 CHECK (cantidad>=0),
  reservado int NOT NULL DEFAULT 0 CHECK (reservado>=0), ubicacion text,
  CHECK (reservado<=cantidad), UNIQUE(producto_id,almacen_id));
CREATE TABLE movimiento (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), producto_id uuid NOT NULL REFERENCES producto,
  almacen_id uuid NOT NULL REFERENCES almacen,
  tipo text NOT NULL CHECK (tipo IN ('entrada','salida','ajuste_entrada','ajuste_salida')),
  cantidad int NOT NULL CHECK (cantidad>0), fecha timestamptz NOT NULL DEFAULT now(), referencia text);
CREATE TABLE conteo (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), almacen_id uuid NOT NULL REFERENCES almacen,
  fecha date NOT NULL DEFAULT current_date, estado text NOT NULL DEFAULT 'abierto' CHECK (estado IN ('abierto','aplicado')));
CREATE TABLE detalle_conteo (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), conteo_id uuid NOT NULL REFERENCES conteo ON DELETE CASCADE,
  producto_id uuid NOT NULL REFERENCES producto, stock_teorico int NOT NULL, stock_fisico int NOT NULL CHECK (stock_fisico>=0),
  diferencia int GENERATED ALWAYS AS (stock_fisico-stock_teorico) STORED, UNIQUE(conteo_id,producto_id));
CREATE TABLE alerta (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), producto_id uuid REFERENCES producto,
  tipo text NOT NULL CHECK (tipo IN ('stock_bajo','obsoleto','credito','orden')), mensaje text NOT NULL,
  atendida boolean NOT NULL DEFAULT false, fecha timestamptz NOT NULL DEFAULT now());

-- ===== ventas =====
CREATE TABLE cotizacion (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), folio text NOT NULL UNIQUE, cliente_id uuid NOT NULL REFERENCES cliente,
  fecha date NOT NULL DEFAULT current_date, vigencia date NOT NULL,
  estado text NOT NULL DEFAULT 'abierta' CHECK (estado IN ('abierta','aceptada','vencida')));
CREATE TABLE detalle_cotizacion (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), cotizacion_id uuid NOT NULL REFERENCES cotizacion ON DELETE CASCADE,
  producto_id uuid NOT NULL REFERENCES producto, cantidad int NOT NULL CHECK (cantidad>0), precio_unitario numeric(14,2) NOT NULL CHECK (precio_unitario>=0));
CREATE TABLE orden_venta (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), folio text NOT NULL UNIQUE, cliente_id uuid NOT NULL REFERENCES cliente,
  cotizacion_id uuid UNIQUE REFERENCES cotizacion, vendedor_id uuid REFERENCES empleado, fecha date NOT NULL DEFAULT current_date,
  comision numeric(14,2) NOT NULL DEFAULT 0 CHECK (comision>=0),
  estado text NOT NULL DEFAULT 'confirmada' CHECK (estado IN ('confirmada','facturada','enviada','entregada','cancelada')));
CREATE TABLE detalle_ov (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), orden_venta_id uuid NOT NULL REFERENCES orden_venta ON DELETE CASCADE,
  producto_id uuid NOT NULL REFERENCES producto, cantidad int NOT NULL CHECK (cantidad>0),
  precio_unitario numeric(14,2) NOT NULL CHECK (precio_unitario>=0), descuento numeric(14,2) NOT NULL DEFAULT 0,
  CHECK (descuento>=0 AND descuento<=cantidad*precio_unitario), UNIQUE(orden_venta_id,producto_id));
CREATE TABLE factura (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), folio text NOT NULL UNIQUE, orden_venta_id uuid NOT NULL REFERENCES orden_venta,
  fecha date NOT NULL DEFAULT current_date, subtotal numeric(14,2) NOT NULL CHECK (subtotal>=0),
  impuestos numeric(14,2) NOT NULL CHECK (impuestos>=0), total numeric(14,2) GENERATED ALWAYS AS (subtotal+impuestos) STORED);
CREATE TABLE pago (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), factura_id uuid NOT NULL REFERENCES factura,
  monto numeric(14,2) NOT NULL CHECK (monto>0), fecha date NOT NULL DEFAULT current_date,
  medio text NOT NULL CHECK (medio IN ('efectivo','transferencia','tarjeta')));
CREATE TABLE envio (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), orden_venta_id uuid NOT NULL REFERENCES orden_venta,
  ruta_id uuid REFERENCES ruta_entrega, remision text NOT NULL UNIQUE, guia text,
  estado text NOT NULL DEFAULT 'preparado' CHECK (estado IN ('preparado','en_camino','entregado')));

-- ===== contabilidad =====
CREATE TABLE plan_cuenta (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), codigo text NOT NULL UNIQUE, nombre text NOT NULL,
  tipo text NOT NULL CHECK (tipo IN ('activo','pasivo','capital','ingreso','gasto')),
  naturaleza text NOT NULL CHECK (naturaleza IN ('deudora','acreedora')), nivel int NOT NULL DEFAULT 1);
CREATE TABLE periodo (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), nombre text NOT NULL UNIQUE, inicio date NOT NULL,
  fin date NOT NULL, cerrado boolean NOT NULL DEFAULT false, CHECK (fin>=inicio));
CREATE TABLE asiento (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), numero text NOT NULL UNIQUE, periodo_id uuid NOT NULL REFERENCES periodo,
  fecha date NOT NULL DEFAULT current_date, descripcion text NOT NULL, referencia text);
CREATE TABLE linea_asiento (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), asiento_id uuid NOT NULL REFERENCES asiento ON DELETE CASCADE,
  cuenta_id uuid NOT NULL REFERENCES plan_cuenta, debe numeric(14,2) NOT NULL DEFAULT 0, haber numeric(14,2) NOT NULL DEFAULT 0,
  CHECK (debe>=0 AND haber>=0 AND (debe=0)<>(haber=0)));
CREATE TABLE presupuesto (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), departamento_id uuid NOT NULL REFERENCES departamento,
  ejercicio int NOT NULL, monto numeric(14,2) NOT NULL CHECK (monto>=0), UNIQUE(departamento_id,ejercicio));

-- ===== recursos humanos =====
CREATE TABLE nomina (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), empleado_id uuid NOT NULL REFERENCES empleado, periodo text NOT NULL,
  total numeric(14,2) NOT NULL CHECK (total>=0), asiento_id uuid REFERENCES asiento, UNIQUE(empleado_id,periodo));
CREATE TABLE vacacion (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), empleado_id uuid NOT NULL REFERENCES empleado,
  inicio date NOT NULL, fin date NOT NULL, aprobada boolean NOT NULL DEFAULT false, CHECK (fin>=inicio));
CREATE TABLE asistencia (id uuid PRIMARY KEY DEFAULT gen_random_uuid(), empleado_id uuid NOT NULL REFERENCES empleado,
  fecha date NOT NULL, estado text NOT NULL CHECK (estado IN ('presente','falta','retardo')), UNIQUE(empleado_id,fecha));

-- ===== reglas de integridad =====
-- Los movimientos actualizan el stock y no se pueden alterar
CREATE FUNCTION fn_movimiento() RETURNS trigger LANGUAGE plpgsql SET search_path=public AS $$
BEGIN
  IF TG_OP <> 'INSERT' THEN RAISE EXCEPTION 'Los movimientos no se editan ni borran; registra un ajuste'; END IF;
  IF NEW.tipo IN ('entrada','ajuste_entrada') THEN
    INSERT INTO stock(producto_id,almacen_id,cantidad) VALUES (NEW.producto_id,NEW.almacen_id,NEW.cantidad)
    ON CONFLICT (producto_id,almacen_id) DO UPDATE SET cantidad = stock.cantidad + EXCLUDED.cantidad;
  ELSE
    UPDATE stock SET cantidad = cantidad - NEW.cantidad
     WHERE producto_id=NEW.producto_id AND almacen_id=NEW.almacen_id AND cantidad - reservado >= NEW.cantidad;
    IF NOT FOUND THEN RAISE EXCEPTION 'Stock insuficiente'; END IF;
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER trg_mov BEFORE INSERT OR UPDATE OR DELETE ON movimiento FOR EACH ROW EXECUTE FUNCTION fn_movimiento();

-- No se registran asientos en periodos cerrados o fuera de fecha
CREATE FUNCTION fn_periodo() RETURNS trigger LANGUAGE plpgsql SET search_path=public AS $$
BEGIN
  IF NOT EXISTS (SELECT 1 FROM periodo WHERE id=NEW.periodo_id AND NOT cerrado AND NEW.fecha BETWEEN inicio AND fin) THEN
    RAISE EXCEPTION 'Periodo cerrado o fecha fuera del periodo';
  END IF;
  RETURN NEW;
END $$;
CREATE TRIGGER trg_periodo BEFORE INSERT OR UPDATE ON asiento FOR EACH ROW EXECUTE FUNCTION fn_periodo();

-- Debe = haber al terminar la transacción
CREATE FUNCTION fn_cuadre() RETURNS trigger LANGUAGE plpgsql SET search_path=public AS $$
DECLARE aid uuid;
BEGIN
  FOREACH aid IN ARRAY ARRAY[OLD.asiento_id, NEW.asiento_id] LOOP
    IF (SELECT sum(debe)-sum(haber) FROM linea_asiento WHERE asiento_id=aid) <> 0 THEN
      RAISE EXCEPTION 'Asiento descuadrado';
    END IF;
  END LOOP;
  RETURN NULL;
END $$;
CREATE CONSTRAINT TRIGGER trg_cuadre AFTER INSERT OR UPDATE OR DELETE ON linea_asiento
  DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION fn_cuadre();

-- Auditoría (el backend indica el usuario con app.usuario_id)
CREATE FUNCTION fn_auditar() RETURNS trigger LANGUAGE plpgsql SET search_path=public AS $$
DECLARE antes jsonb; despues jsonb;
BEGIN
  IF TG_OP<>'INSERT' THEN antes := to_jsonb(OLD); END IF;
  IF TG_OP<>'DELETE' THEN despues := to_jsonb(NEW); END IF;
  INSERT INTO auditoria(tabla_origen,registro_id,usuario_id,accion,valores_anteriores,valores_nuevos)
  VALUES (TG_TABLE_NAME, (coalesce(despues,antes)->>'id')::uuid,
          nullif(current_setting('app.usuario_id',true),'')::uuid, TG_OP, antes, despues);
  RETURN NULL;
END $$;

-- Auditoría en todas las tablas y RLS activado (nadie entra por la API pública de Supabase)
DO $$
DECLARE t text;
BEGIN
  FOR t IN SELECT tablename FROM pg_tables WHERE schemaname='public' LOOP
    EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', t);
    IF t <> 'auditoria' THEN
      EXECUTE format('CREATE TRIGGER trg_aud AFTER INSERT OR UPDATE OR DELETE ON public.%I FOR EACH ROW EXECUTE FUNCTION public.fn_auditar()', t);
    END IF;
  END LOOP;
END $$;

-- ===== vistas de reportería =====
CREATE VIEW v_stock_bajo WITH (security_invoker=true) AS
  SELECT p.id, p.sku, p.nombre, p.punto_reorden, coalesce(sum(s.cantidad-s.reservado),0) AS disponible
  FROM producto p LEFT JOIN stock s ON s.producto_id=p.id
  GROUP BY p.id HAVING coalesce(sum(s.cantidad-s.reservado),0) < p.punto_reorden;
CREATE VIEW v_balance_prueba WITH (security_invoker=true) AS
  SELECT c.codigo, c.nombre, coalesce(sum(l.debe),0) AS debe, coalesce(sum(l.haber),0) AS haber
  FROM plan_cuenta c LEFT JOIN linea_asiento l ON l.cuenta_id=c.id GROUP BY c.id ORDER BY c.codigo;
CREATE VIEW v_saldo_cliente WITH (security_invoker=true) AS
  SELECT c.id, c.nombre, c.limite_credito,
    coalesce(sum(f.total - coalesce((SELECT sum(monto) FROM pago WHERE factura_id=f.id),0)),0) AS saldo
  FROM cliente c LEFT JOIN orden_venta o ON o.cliente_id=c.id LEFT JOIN factura f ON f.orden_venta_id=o.id GROUP BY c.id;
COMMIT;

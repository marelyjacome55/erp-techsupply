-- Datos de demostración. Ejecutar después de 01_schema.sql, una sola vez.
BEGIN;
INSERT INTO departamento(nombre) VALUES ('Administración'),('Almacén'),('Comercial');
INSERT INTO rol(nombre) VALUES ('admin'),('comprador'),('almacenista'),('vendedor'),('contador'),('gerente'),('rrhh');
INSERT INTO proveedor(nombre,contacto,condiciones_pago) VALUES ('Proveedor Demo','ventas@demo.example','30 días');
INSERT INTO producto(sku,nombre,categoria,linea,proveedor_id,precio,costo,punto_reorden)
  SELECT v.sku,v.nombre,v.categoria,v.linea,p.id,v.precio,v.costo,v.pr FROM proveedor p,
  (VALUES ('MEM-001','Memoria RAM 8 GB','Memorias','Componentes',650,450,10),
          ('CAB-001','Cable de red Cat6 2 m','Cables','Suministros TI',80,35,50)) AS v(sku,nombre,categoria,linea,precio,costo,pr);
INSERT INTO almacen(codigo,ubicacion,capacidad) VALUES ('ALM-01','Almacén logístico',10000);
INSERT INTO cliente(nombre,contacto,limite_credito,zona_entrega) VALUES ('Cliente Demo','compras@cliente.example',50000,'Centro');
INSERT INTO plan_cuenta(codigo,nombre,tipo,naturaleza) VALUES
  ('102','Bancos','activo','deudora'),('105','Clientes','activo','deudora'),('115','Inventario','activo','deudora'),
  ('118','IVA acreditable','activo','deudora'),('201','Proveedores','pasivo','acreedora'),('208','IVA trasladado','pasivo','acreedora'),
  ('216','Retenciones por pagar','pasivo','acreedora'),('301','Capital social','capital','acreedora'),
  ('401','Ventas','ingreso','acreedora'),('501','Costo de ventas','gasto','deudora'),('601','Sueldos','gasto','deudora');
INSERT INTO periodo(nombre,inicio,fin) VALUES ('2026-12','2026-12-01','2026-12-31');
INSERT INTO movimiento(producto_id,almacen_id,tipo,cantidad,referencia)
  SELECT p.id,a.id,'entrada',20,'INICIAL' FROM producto p, almacen a;
COMMIT;

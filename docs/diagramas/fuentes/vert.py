from comun import FUENTE, RAIZ, png  # rutas, tipografía y conversión a PNG
import textwrap
src=open(__import__('os').path.join(__import__('os').path.dirname(__file__),'clases.py')).read(); exec(src[:src.index("d=D('maestra',1300,620)")])
OUT={}
def save(s,title,notes=()):
    own=MOD[s.m]; n=list(notes)
    n.append(('Recuadros grises: clases de otro módulo. ' if any(TM[b]!=s.m for b in s.b) else '')+'Las llaves foráneas se muestran como asociaciones, no como atributos.')
    n.append('   '.join(x for x in ['Rombo negro: composición (el detalle se borra con su documento).' if any(k[0] in own and v['comp'] for k,v in FK.items()) else '','/ : atributo calculado.' if any(a[3] for t in own for a in T[t]) else '','[0..1]: atributo opcional.' if any(not a[2] and not a[3] for t in own for a in T[t]) else '','{a\u00a0|\u00a0b}: valores permitidos.' if any(a[4] for t in own for a in T[t]) else ''] if x))
    if any(OPS.get(t) for t in own): n.append(f'Las operaciones son funciones de backend/app/modules/{s.m}/service.py.')
    y=max(b[1]+b[3] for b in s.b.values()); y=max(y,s.h)+26; tmp=[]
    s.t(s.w/2,28,'ERP TechSupply Solutions',18,'bold','middle',to=tmp); s.t(s.w/2,52,f'Clases del Dominio: {title}',17,'bold','middle',to=tmp)
    s.o.append(f'<path d="M20,{y} H{s.w-20}" stroke="#CBD5E1"/>'); y+=20
    for a in n:
        for l in textwrap.wrap(a,int((s.w-40)/5.95)): s.t(20,y,l,12.5,f='#475569',to=tmp); y+=18
    H=round(y+4); d=f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{H}" viewBox="0 0 {s.w} {H}"><rect width="100%" height="100%" fill="#FFFFFF"/>'+'\n'.join(s.l+s.o+tmp)+'</svg>'
    f='D-Clases-'+FN[s.m]+'-Vertical'; open(f+'.svg','w').write(d); png(bytestring=d.encode(),write_to=f+'.png',scale=3)
    print(f,s.w,H,'letra %.1f pt'%(13*min(468/s.w,600/H)))
D.save=save
def bot(d,t): b=d.b[t]; return b[1]+b[3]
def mid(d,t): b=d.b[t]; return b[0]+b[2]/2

# 1 Maestra
d=D('maestra',650,0); L,Rr,w=20,360,270
d.cls('proveedor',L,80,w); d.cls('ruta_entrega',Rr,80,w); y=bot(d,'proveedor')+64
d.cls('producto',L,y,w); d.cls('cliente',Rr,y,w); y=bot(d,'producto')+44
d.cls('departamento',L,y,w); d.cls('empleado',Rr,y,w); d.cls('almacen',L,bot(d,'departamento')+34,w)
d.rel(('producto','proveedor_id'),'t',.5,'b',.5); d.rel(('cliente','ruta_id'),'t',.5,'b',.5); d.rel(('empleado','departamento_id'),'l',y+47,'r',y+47)
d.save('Gestión Maestra',['Todas usan el CRUD genérico (C-07): listar(), obtener(), crear(), actualizar() y eliminar().','Almacen se asocia con clases de Compras, Inventario y Ventas.'])

# 2 Compras
d=D('compras',830,0); a,b,c=20,282,545
d.ext('proveedor',b,80,195); d.cls('historial_precio',c,80,245); d.ext('producto',c,bot(d,'historial_precio')+56,245)
y=bot(d,'producto')+56; d.ext('almacen',a,bot(d,'producto')-54,195)
d.cls('recepcion',a,y,195); d.cls('orden_compra',b,y,195); d.cls('requisicion',c,y,245)
y2=bot(d,'orden_compra')+66; d.cls('detalle_recepcion',a,y2,195); d.cls('detalle_oc',b,y2,195); d.cls('devolucion_compra',a,bot(d,'detalle_recepcion')+60,195)
d.rel(('historial_precio','proveedor_id'),'l',115,'r',115); d.rel(('historial_precio','producto_id'),'b',.5,'t',.5); d.rel(('requisicion','producto_id'),'t',.5,'b',.5)
d.rel(('orden_compra','proveedor_id'),'t',.5,'b',.5); d.rel(('recepcion','almacen_id'),'t',.5,'b',.5)
d.rel(('recepcion','orden_compra_id'),'r',y+90,'l',y+90); d.rel(('orden_compra','requisicion_id'),'r',y+90,'l',y+90)
d.rel(('detalle_recepcion','recepcion_id'),'t',.5,'b',.5); d.rel(('detalle_oc','orden_compra_id'),'t',.5,'b',.5); d.rel(('detalle_recepcion','detalle_oc_id'),'r',y2+55,'l',y2+55)
d.rel(('devolucion_compra','detalle_recepcion_id'),'t',.5,'b',.5); d.rel(('detalle_oc','producto_id'),'r',y2+55,'r',.5,mid=814)
d.save('Compras')

# 3 Inventario
d=D('inventario',710,0); L,Rr,w=20,375,275
d.cls('conteo',Rr,80,w); d.cls('detalle_conteo',Rr,bot(d,'conteo')+64,w); B=bot(d,'detalle_conteo')
d.cls('alerta',L,0,w); h=d.b['alerta'][3]; del d.b['alerta']; d.o=d.o[:]  # medir
d2=D('inventario',710,0); d2.cls('conteo',Rr,80,w); d2.cls('detalle_conteo',Rr,d.b['detalle_conteo'][1],w); d=d2; d.cls('alerta',L,B-h,w)
d.ext('producto',L,B+60,630); y=bot(d,'producto')+60; d.cls('stock',L,y,w); d.cls('movimiento',Rr,y,w); d.ext('almacen',L,bot(d,'movimiento')+58,630)
for t in ('alerta','detalle_conteo'): d.rel((t,'producto_id'),'b',.5,'t',mid(d,t))
for t in ('stock','movimiento'): d.rel((t,'producto_id'),'t',.5,'b',mid(d,t)); d.rel((t,'almacen_id'),'b',.5,'t',mid(d,t))
d.rel(('detalle_conteo','conteo_id'),'t',.5,'b',.5); d.rel(('conteo','almacen_id'),'r',150,'r',.5,mid=688)
d.save('Inventario')

# 4 Ventas
d=D('ventas',830,0); a,b,c,w=20,305,590,210
d.ext('empleado',b+55,74,155); d.ext('cliente',a,166,400); y=bot(d,'cliente')+62
d.cls('cotizacion',a,y,w); d.cls('orden_venta',b,y,w); d.cls('factura',c,y,220); d.cls('pago',c,y-58-168,220)
y2=bot(d,'orden_venta')+68; d.cls('detalle_cotizacion',a,y2,w); d.cls('detalle_ov',b,y2,w); d.cls('envio',c,bot(d,'factura')+56,220)
d.ext('ruta_entrega',c,bot(d,'envio')+52,220); d.ext('almacen',c,bot(d,'ruta_entrega')+34,220); d.ext('producto',a,d.b['almacen'][1],w*2+75)
d.rel(('orden_venta','vendedor_id'),'t',b+180,'b',b+180,role='vendedor'); d.rel(('orden_venta','cliente_id'),'t',b+60,'b',b+60); d.rel(('cotizacion','cliente_id'),'t',.5,'b',a+w/2)
d.rel(('orden_venta','cotizacion_id'),'l',y+70,'r',y+70); d.rel(('factura','orden_venta_id'),'l',y+70,'r',y+70); d.rel(('pago','factura_id'),'b',.5,'t',.5)
d.rel(('detalle_cotizacion','cotizacion_id'),'t',.5,'b',.5); d.rel(('detalle_ov','orden_venta_id'),'t',.5,'b',.5)
d.rel(('envio','orden_venta_id'),'l',d.b['envio'][1]+50,'r',y+190,mid=553); d.rel(('envio','ruta_id'),'b',.5,'t',.5)
for t in ('detalle_cotizacion','detalle_ov'): d.rel((t,'producto_id'),'b',.5,'t',mid(d,t))
d.rel(('detalle_ov','almacen_id'),'r',y2+100,'l',d.b['almacen'][1]+20,mid=553)
d.save('Ventas')

# 5 Contabilidad
d=D('contabilidad',830,0)
d.ext('nomina',b,80,w); y=196; d.cls('periodo',a,y,w); d.cls('asiento',b,y,w); d.cls('linea_asiento',c,y,220); d.cls('plan_cuenta',c,bot(d,'linea_asiento')+66,220)
y2=bot(d,'asiento')+70; d.cls('cuenta_pagar',b,y2,w); d.ext('proveedor',a,y2+10,w); d.ext('recepcion',a,y2+100,w)
y3=max(bot(d,'cuenta_pagar'),bot(d,'plan_cuenta')-60)+66; d.cls('pago_proveedor',b,y3,w); d.ext('departamento',c,bot(d,'plan_cuenta')+50,220); d.cls('presupuesto',c,bot(d,'departamento')+60,220)
d.rel(('nomina','asiento_id'),'b',.5,'t',.5); d.rel(('asiento','periodo_id'),'l',y+70,'r',y+70); d.rel(('linea_asiento','asiento_id'),'l',y+70,'r',y+70); d.rel(('linea_asiento','cuenta_id'),'b',.5,'t',.5)
d.rel(('cuenta_pagar','proveedor_id'),'l',y2+37,'r',y2+37); d.rel(('cuenta_pagar','recepcion_id'),'l',y2+127,'r',y2+127); d.rel(('pago_proveedor','cuenta_pagar_id'),'t',.5,'b',.5); d.rel(('presupuesto','departamento_id'),'t',.5,'b',.5)
d.save('Contabilidad')

# 6 RRHH
d=D('rrhh',650,0); L,Rr,w=20,360,270
d.cls('asistencia',L,80,w); d.cls('vacacion',Rr,80,w); d.ext('empleado',L,bot(d,'vacacion')+64,610); y=bot(d,'empleado')+64
d.cls('nomina',L,y,w); d.ext('asiento',Rr,y+60,w)
for t in ('asistencia','vacacion'): d.rel((t,'empleado_id'),'b',.5,'t',mid(d,t))
d.rel(('nomina','empleado_id'),'t',.5,'b',mid(d,'nomina')); d.rel(('nomina','asiento_id'),'r',y+87,'l',y+87)
d.save('Recursos Humanos',['Nomina.total es el neto a pagar: sueldo + comisiones - descuento_faltas - retenciones.'])

# 7 Seguridad
d=D('seguridad',680,0); L,Rr,w=20,390,270
d.ext('empleado',L,80,w); d.cls('usuario',L,bot(d,'empleado')+64,w); y=d.b['usuario'][1]
d.cls('usuario_rol',Rr,y,w); d.cls('rol',Rr,bot(d,'usuario_rol')+64,w); d.cls('rol_permiso',Rr,bot(d,'rol')+64,w); d.cls('permiso',Rr,bot(d,'rol_permiso')+64,w)
d.cls('auditoria',L,bot(d,'usuario')+50,w)
d.rel(('usuario','empleado_id'),'t',.5,'b',.5); d.rel(('usuario_rol','usuario_id'),'l',y+40,'r',y+40); d.rel(('usuario_rol','rol_id'),'b',.5,'t',.5)
d.rel(('rol_permiso','rol_id'),'t',.5,'b',.5); d.rel(('rol_permiso','permiso_id'),'b',.5,'t',.5)
ny=bot(d,'permiso')+40; nx,nw,nh=20,640,70   # nota UML
d.l.append(f'<path d="M{nx},{ny} H{nx+nw-16} L{nx+nw},{ny+16} V{ny+nh} H{nx} Z M{nx+nw-16},{ny} V{ny+16} H{nx+nw}" fill="#FEF9C3" stroke="{INK}" stroke-width="1.2"/>')
d.t(nx+14,ny+27,'Permiso y RolPermiso existen en la base de datos, pero el código aún no las usa:',14,'bold'); d.t(nx+14,ny+50,'el acceso se controla solo por roles (Usuario, UsuarioRol y Rol).',14)
px=d.b['permiso']; d.l.append(f'<path d="M{mid(d,"permiso")},{bot(d,"permiso")} V{ny}" stroke="{INK}" stroke-dasharray="5 4" fill="none"/>')
rx,ry=Rr,d.b['rol_permiso'][1]+34; d.l.append(f'<path d="M{rx},{ry} H340 V{ny}" stroke="{INK}" stroke-dasharray="5 4" fill="none"/>')
d.h=ny+nh; d.save('Seguridad',['Auditoria no tiene llaves foráneas: guarda usuario_id y registro_id como valores, y la llenan los triggers de la base (C-04).'])
exp={(t,x[0]) for t in T for x in T[t]}; assert not set(FK)-used and not exp-attrs; print('clases',len(T),'atributos',len(attrs),'relaciones',len(used))

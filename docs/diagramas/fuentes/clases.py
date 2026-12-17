from comun import FUENTE, RAIZ, png  # rutas, tipografía y conversión a PNG
import re,glob,ast
from html import escape as e
R=RAIZ
# ---------- leer esquema ----------
sql='\n'.join(re.sub(r'--.*','',open(f).read()) for f in sorted(glob.glob(R+'database/*.sql')) if '02_seed' not in f)
def split(s):
    o=[];d=0;c=''
    for ch in s:
        d+=(ch=='(')-(ch==')')
        if ch==',' and d==0: o.append(c.strip());c=''
        else: c+=ch
    return o+[c.strip()]
TY={'uuid':'UUID','text':'str','numeric':'Decimal','int':'int','date':'date','timestamptz':'datetime','boolean':'bool','jsonb':'dict'}
T={};FK={}
def col(t,c):
    if re.match(r'(check|unique|primary)\b',c,re.I): return
    m=re.match(r'(\w+) (\w+)',c); n,ty=m[1],m[2]
    if n.upper() in('CHECK','UNIQUE','PRIMARY'): return
    ref=re.search(r'references (\w+)\b(?!\.)',c,re.I); nn=bool(re.search(r'not null|primary key',c,re.I))
    if ref and ref[1]!='auth':
        FK[(t,n)]=dict(p=ref[1],nn=nn,uq=bool(re.search(r'\bunique\b',c,re.I)),comp=bool(re.search('on delete cascade',c,re.I)));return
    vals=re.search(r"in\s*\(('[^)]*)\)",c,re.I)
    T[t].append((n,TY[ty],nn,'generated always' in c.lower(),re.findall(r"'(\w+)'",vals[1]) if vals else []))
for m in re.finditer(r'create table (?:if not exists )?(\w+)\s*\(',sql,re.I):
    i=m.end();d=1;j=i
    while d: d+=(sql[j]=='(')-(sql[j]==')');j+=1
    T[m[1]]=[]
    for c in split(re.sub(r'\s+',' ',sql[i:j-1])): col(m[1],c)
for m in re.finditer(r'alter table (\w+) add column if not exists ([^;]+);',sql,re.I): col(m[1],m[2])
for m in re.finditer(r'create unique index if not exists \w+ on (\w+) \((\w+)\);',sql,re.I):
    if (m[1],m[2]) in FK: FK[(m[1],m[2])]['uq']=True
for k in (('usuario_rol','usuario_id'),('usuario_rol','rol_id'),('rol_permiso','rol_id'),('rol_permiso','permiso_id')):
    FK[k].update(nn=True,comp=False)   # parte de la llave primaria
assert len(T)==42,len(T)
def N(t): return {'detalle_oc':'DetalleOC','detalle_ov':'DetalleOV'}.get(t,''.join(p.capitalize() for p in t.split('_')))
OPS={'requisicion':['crear_requisicion','cancelar_requisicion','generar_requisiciones_automaticas'],'orden_compra':['crear_orden','detalle_orden','cambiar_estado_orden'],
'recepcion':['registrar_recepcion'],'devolucion_compra':['registrar_devolucion'],'periodo':['periodo_para','cerrar_periodo'],'asiento':['registrar_asiento','detalle_asiento'],
'plan_cuenta':['balanza','mayor','estados_financieros'],'cuenta_pagar':['pagar_proveedor'],'movimiento':['registrar_movimiento'],'conteo':['crear_conteo','detalle_conteo','aplicar_conteo'],
'alerta':['atender_alerta'],'asistencia':['resumen_asistencia'],'vacacion':['saldo_vacaciones','solicitar_vacaciones','aprobar_vacaciones','cancelar_vacaciones'],
'nomina':['calcular_nomina','generar_nomina'],'usuario':['listar','obtener','crear','actualizar'],'rol':['roles_disponibles'],
'cotizacion':['crear_cotizacion','detalle_cotizacion','marcar_vencidas','convertir_cotizacion'],'orden_venta':['crear_orden','detalle_orden','cancelar_orden'],
'factura':['facturar','cuentas_por_cobrar'],'envio':['crear_envio','despachar_envio','entregar_envio'],'pago':['registrar_pago']}
XOPS={('compras','proveedor'):['desempeno_proveedor'],('ventas','cliente'):['credito_cliente'],('inventario','producto'):['analisis_abc_rotacion']}
MOD={'maestra':['proveedor','producto','cliente','almacen','ruta_entrega','departamento','empleado'],
'compras':['requisicion','orden_compra','detalle_oc','recepcion','detalle_recepcion','devolucion_compra','historial_precio'],
'inventario':['stock','movimiento','conteo','detalle_conteo','alerta'],
'ventas':['cotizacion','detalle_cotizacion','orden_venta','detalle_ov','factura','pago','envio'],
'contabilidad':['plan_cuenta','periodo','asiento','linea_asiento','presupuesto','cuenta_pagar','pago_proveedor'],
'rrhh':['asistencia','vacacion','nomina'],'seguridad':['usuario','rol','permiso','usuario_rol','rol_permiso','auditoria']}
TM={t:m for m,l in MOD.items() for t in l}; assert set(TM)==set(T)
for m in MOD:   # cada función pública de service.py aparece como operación
    try: src=open(R+f'backend/app/modules/{m}/service.py').read()
    except FileNotFoundError: continue
    f={x.name for x in ast.parse(src).body if isinstance(x,ast.FunctionDef) and x.name[0]!='_'}
    g={o for t in MOD[m] for o in OPS.get(t,[])}|{o for (mm,_),l in XOPS.items() if mm==m for o in l}
    assert f==g,(m,f^g)
# ---------- dibujo ----------
INK='#334155';GREY='#F1F5F9'
COL=dict(maestra='#FEF3C7',compras='#DCFCE7',inventario='#CFFAFE',ventas='#DBEAFE',contabilidad='#EDE9FE',rrhh='#FCE7F3',seguridad='#E2E8F0')
TIT=dict(maestra='Gestión Maestra',compras='Compras',inventario='Inventario',ventas='Ventas',contabilidad='Contabilidad',rrhh='Recursos Humanos',seguridad='Seguridad')
used=set();attrs=set()
class D:
    def __init__(s,mod,w,h): s.m,s.w,s.h=mod,w,h;s.o=[];s.l=[];s.b={}
    def t(s,x,y,txt,size=13,w='normal',a='start',f='#0F172A',st='normal',to=None):
        (to if to is not None else s.o).append(f'<text x="{x}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{w}" font-style="{st}" text-anchor="{a}" fill="{f}">{e(txt)}</text>')
    def rect(s,x,y,w,h,f): s.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}" stroke="{INK}" stroke-width="1.3"/>')
    def cls(s,t,x,y,w=250):
        rows=[]
        for n,ty,nn,der,v in T[t]:
            attrs.add((t,n)); rows.append((('/' if der else '+')+f'{n}: {ty}'+('' if nn or der else ' [0..1]'),0))
            line=''
            for i,q in enumerate(v):
                q+=' |' if i<len(v)-1 else ''
                if len(line+q)>(w-40)/6.1: rows.append(('{'*(not rows[-1][1])+line,1));line=''
                line+=q+' '
            if v: rows.append((('{' if not rows[-1][1] else '')+line.strip()+'}',1))
        ops=OPS.get(t,[]); hh=30; h=hh+len(rows)*18+10+(len(ops)*18+10 if ops else 0)
        s.rect(x,y,w,h,'#FFFFFF'); s.rect(x,y,w,hh,COL[s.m]); s.t(x+w/2,y+20,N(t),15,'bold','middle')
        for i,(r,k) in enumerate(rows): s.t(x+(24 if k else 10),y+hh+18+i*18,r,11.5 if k else 13,f='#64748B' if k else '#0F172A')
        if ops:
            yy=y+hh+len(rows)*18+10; s.o.append(f'<path d="M{x},{yy} H{x+w}" stroke="{INK}"/>')
            for i,r in enumerate(ops): s.t(x+10,yy+18+i*18,f'+{r}()')
        s.b[t]=(x,y,w,h); return y+h
    def ext(s,t,x,y,w=200,h=54):
        ops=XOPS.get((s.m,t),[]); 
        if ops: h+=26
        s.rect(x,y,w,h,GREY); s.t(x+w/2,y+21,N(t),15,'bold','middle'); s.t(x+w/2,y+40,f'(de {TIT[TM[t]]})',12,a='middle',f='#64748B',st='italic')
        for o in ops: s.o.append(f'<path d="M{x},{y+50} H{x+w}" stroke="{INK}"/>'); s.t(x+w/2,y+68,f'+{o}()',13,a='middle')
        s.b[t]=(x,y,w,h)
    def pt(s,t,side,at):
        x,y,w,h=s.b[t]
        lo,L=(x,w) if side in 'tb' else (y,h)
        p=at if at>1 else lo+L*at
        assert lo<=p<=lo+L,(t,side,at,lo,L)
        return {'t':(p,y),'b':(p,y+h),'l':(x,p),'r':(x+w,p)}[side]
    def rel(s,fk,cs,ca,ps,pa,mid=None,role=None):
        """fk=(tabla hija, columna): multiplicidades tomadas de la base"""
        used.add(fk); k=FK[fk]; c=s.pt(fk[0],cs,ca); p=s.pt(k['p'],ps,pa)
        V='tb'
        if cs in V and ps in V: pts=[c,p] if c[0]==p[0] else [c,(c[0],mid),(p[0],mid),p]
        elif cs not in V and ps not in V: pts=[c,p] if c[1]==p[1] else [c,(mid,c[1]),(mid,p[1]),p]
        elif cs in V: pts=[c,(c[0],p[1]),p]
        else: pts=[c,(p[0],c[1]),p]
        s.l.append('<path d="M'+' L'.join(f'{a},{b}' for a,b in pts)+f'" fill="none" stroke="{INK}" stroke-width="1.5"/>')
        dx,dy={'t':(0,-1),'b':(0,1),'l':(-1,0),'r':(1,0)}[ps]; off=0
        if k['comp']:
            q=[(p[0],p[1]),(p[0]+dx*9-dy*6,p[1]+dy*9+dx*6),(p[0]+dx*18,p[1]+dy*18),(p[0]+dx*9+dy*6,p[1]+dy*9-dx*6)]
            s.l.append('<polygon points="'+' '.join(f'{a},{b}' for a,b in q)+f'" fill="{INK}"/>'); off=16
        child='0..1' if k['uq'] else MIN.get(fk,'0..*')
        s.lab(p,ps,'1' if k['nn'] else '0..1',off); s.lab(c,cs,child,0)
        if role: s.lab(p,ps,role,off,True)
    def lab(s,p,side,txt,off,other=False):
        x,y=p
        if side=='t': a=(x-7 if other else x+7,y-8-off,'end' if other else 'start')
        if side=='b': a=(x-7 if other else x+7,y+17+off,'end' if other else 'start')
        if side=='r': a=(x+7+off,y+17 if other else y-7,'start')
        if side=='l': a=(x-7-off,y+17 if other else y-7,'end')
        s.t(a[0],a[1],txt,13,a=a[2],w='normal' if other else 'bold',st='italic' if other else 'normal',to=s.l)
    def save(s,title,notes=()):
        notes=list(notes)+['Los recuadros grises son clases de otro módulo. Las llaves foráneas se muestran como asociaciones, no como atributos.' if any(b in s.b for b in T if TM[b]!=s.m) else 'Las llaves foráneas se muestran como asociaciones, no como atributos.',
          '   ·   '.join(x for x in [any(k[0] in MOD[s.m] and v['comp'] for k,v in FK.items()) and 'Rombo negro: composición (el detalle se borra con su documento)', any(a[3] for t in MOD[s.m] for a in T[t]) and '/ atributo calculado', '[0..1] atributo opcional' if any(not a[2] and not a[3] for t in MOD[s.m] for a in T[t]) else '', any(a[4] for t in MOD[s.m] for a in T[t]) and '{a | b} valores permitidos'] if x)]
        notes=[n for n in notes if n]
        if any(OPS.get(t) for t in MOD[s.m]): notes.append('Las operaciones están implementadas como funciones en '+f'backend/app/modules/{s.m}/service.py.')
        H=s.h+len(notes)*20+24; tmp=[]
        s.t(s.w/2,34,f'ERP TechSupply Solutions - Clases del Dominio: {title}',20,'bold','middle',to=tmp)
        s.o.append(f'<path d="M40,{s.h} H{s.w-40}" stroke="#CBD5E1"/>')
        for i,n in enumerate(notes): s.t(40,s.h+22+i*20,n,12.5,f='#475569',to=tmp)
        d=f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{H}" viewBox="0 0 {s.w} {H}"><rect width="100%" height="100%" fill="#FFFFFF"/>'+'\n'.join(s.l+s.o+tmp)+'</svg>'
        n='D-Clases-'+FN[s.m]; open(n+'.svg','w').write(d); png(bytestring=d.encode(),write_to=n+'.png',scale=2)
FN=dict(maestra='1-Maestra',compras='2-Compras',inventario='3-Inventario',ventas='4-Ventas',contabilidad='5-Contabilidad',rrhh='6-RRHH',seguridad='7-Seguridad')
MIN={('detalle_oc','orden_compra_id'):'1..*',('detalle_recepcion','recepcion_id'):'1..*',('detalle_cotizacion','cotizacion_id'):'1..*',('detalle_ov','orden_venta_id'):'1..*',('detalle_conteo','conteo_id'):'1..*',('linea_asiento','asiento_id'):'2..*'}

d=D('maestra',1300,620)
for i,t in enumerate(['proveedor','ruta_entrega','departamento','almacen']): d.cls(t,40+i*320,80,260)
for i,t in enumerate(['producto','cliente','empleado']): d.cls(t,40+i*320,340,260)
d.rel(('producto','proveedor_id'),'t',.5,'b',.5); d.rel(('cliente','ruta_id'),'t',.5,'b',.5); d.rel(('empleado','departamento_id'),'t',.5,'b',.5)
d.save('Gestión Maestra',['Todas usan el CRUD genérico (C-07): listar(), obtener(), crear(), actualizar() y eliminar(). Almacen se asocia con clases de Compras, Inventario y Ventas.'])

d=D('compras',1440,1010)
d.ext('almacen',75,80); d.ext('proveedor',455,80,220); d.cls('historial_precio',800,80,240); d.ext('producto',1160,80,220)
d.cls('recepcion',40,290,270); d.cls('orden_compra',430,290,270); d.cls('requisicion',800,290,290)
d.cls('detalle_recepcion',40,590,270); d.cls('detalle_oc',430,590,270); d.cls('devolucion_compra',40,820,270)
d.rel(('recepcion','almacen_id'),'t',.5,'b',.5); d.rel(('orden_compra','proveedor_id'),'t',.5,'b',.5)
d.rel(('historial_precio','proveedor_id'),'l',115,'r',115); d.rel(('historial_precio','producto_id'),'r',107,'l',107)
d.rel(('recepcion','orden_compra_id'),'r',380,'l',380); d.rel(('orden_compra','requisicion_id'),'r',380,'l',380)
d.rel(('detalle_recepcion','recepcion_id'),'t',.5,'b',.5); d.rel(('detalle_oc','orden_compra_id'),'t',.5,'b',.5)
d.rel(('detalle_recepcion','detalle_oc_id'),'r',640,'l',640); d.rel(('devolucion_compra','detalle_recepcion_id'),'t',.5,'b',.5)
d.rel(('requisicion','producto_id'),'r',380,'b',1215); d.rel(('detalle_oc','producto_id'),'r',640,'b',1320)
d.save('Compras')

d=D('inventario',1340,760)
d.ext('producto',40,80,1260); d.cls('alerta',40,240,270); d.cls('stock',370,240,270); d.cls('movimiento',700,240,270); d.cls('detalle_conteo',1030,240,270)
d.ext('almacen',370,560,600); d.cls('conteo',1030,520,270)
for t in ('alerta','stock','movimiento','detalle_conteo'): d.rel((t,'producto_id'),'t',.5,'b',d.b[t][0]+d.b[t][2]/2)
d.rel(('stock','almacen_id'),'b',505,'t',505); d.rel(('movimiento','almacen_id'),'b',835,'t',835); d.rel(('detalle_conteo','conteo_id'),'b',.5,'t',.5)
d.rel(('conteo','almacen_id'),'l',590,'r',590); d.save('Inventario')

d=D('ventas',1500,960)
d.ext('cliente',40,80,560); d.ext('empleado',780,80,260)
d.cls('cotizacion',40,250,270); d.cls('orden_venta',410,250,270); d.cls('factura',780,250,260); d.cls('pago',1180,250,280)
d.cls('detalle_cotizacion',40,600,270); d.cls('detalle_ov',410,600,270); d.cls('envio',780,540,260); d.ext('ruta_entrega',1180,590,280)
d.ext('producto',40,850,640); d.ext('almacen',780,850,260)
d.rel(('cotizacion','cliente_id'),'t',.5,'b',175); d.rel(('orden_venta','cliente_id'),'t',500,'b',500); d.rel(('orden_venta','vendedor_id'),'t',640,'l',107,role='vendedor')
d.rel(('orden_venta','cotizacion_id'),'l',320,'r',320); d.rel(('factura','orden_venta_id'),'l',320,'r',320); d.rel(('pago','factura_id'),'l',320,'r',320)
d.rel(('detalle_cotizacion','cotizacion_id'),'t',.5,'b',.5); d.rel(('detalle_ov','orden_venta_id'),'t',.5,'b',.5)
d.rel(('envio','orden_venta_id'),'l',620,'r',430,mid=735); d.rel(('envio','ruta_id'),'r',617,'l',617)
d.rel(('detalle_cotizacion','producto_id'),'b',.5,'t',175); d.rel(('detalle_ov','producto_id'),'b',.5,'t',545); d.rel(('detalle_ov','almacen_id'),'r',700,'l',877,mid=735)
d.save('Ventas')

d=D('contabilidad',1500,960)
d.ext('nomina',405,80,260)
d.cls('periodo',40,230,260); d.cls('asiento',400,230,270); d.cls('linea_asiento',790,230,230); d.cls('plan_cuenta',1160,230,300)
d.rel(('asiento','periodo_id'),'l',300,'r',300); d.rel(('linea_asiento','asiento_id'),'l',300,'r',300); d.rel(('linea_asiento','cuenta_id'),'r',300,'l',300)
d.rel(('nomina','asiento_id'),'b',535,'t',535)
d.ext('proveedor',40,590,260); d.ext('recepcion',40,720,260); d.cls('cuenta_pagar',400,560,270); d.cls('pago_proveedor',790,560,280)
d.rel(('cuenta_pagar','proveedor_id'),'l',617,'r',617); d.rel(('cuenta_pagar','recepcion_id'),'l',747,'r',747) if d.b['cuenta_pagar'][3]>190 else d.rel(('cuenta_pagar','recepcion_id'),'l',700,'r',747,mid=350)
d.rel(('pago_proveedor','cuenta_pagar_id'),'l',617,'r',617)
d.ext('departamento',1200,560,260); d.cls('presupuesto',1200,720,260); d.rel(('presupuesto','departamento_id'),'t',.5,'b',.5)
d.h=870; d.save('Contabilidad')

d=D('rrhh',1180,600)
d.ext('empleado',40,80,1100); d.cls('asistencia',40,230,290); d.cls('vacacion',420,230,290); d.cls('nomina',800,230,340); d.ext('asiento',840,510,260)
for t in ('asistencia','vacacion','nomina'): d.rel((t,'empleado_id'),'t',.5,'b',d.b[t][0]+d.b[t][2]/2)
d.rel(('nomina','asiento_id'),'b',.5,'t',.5); d.save('Recursos Humanos',['Nomina.total es el neto a pagar: sueldo + comisiones - descuento_faltas - retenciones.'])

d=D('seguridad',1500,640)
d.ext('empleado',40,80,260); d.cls('usuario',40,240,260); d.cls('usuario_rol',400,240,200); d.cls('rol',700,240,220); d.cls('rol_permiso',1010,240,200); d.cls('permiso',1290,240,170)
d.cls('auditoria',400,400,300)
d.rel(('usuario','empleado_id'),'t',.5,'b',.5); d.rel(('usuario_rol','usuario_id'),'l',285,'r',285); d.rel(('usuario_rol','rol_id'),'r',285,'l',285)
d.rel(('rol_permiso','rol_id'),'l',285,'r',285); d.rel(('rol_permiso','permiso_id'),'r',285,'l',285)
d.save('Seguridad',['Auditoria no tiene llave foránea: guarda usuario_id y registro_id como valores, y la llenan los triggers de la base (C-04).','Permiso y RolPermiso existen en la base, pero el código controla el acceso solo con roles.'])

exp={(t,a[0]) for t in T for a in T[t]}
print('clases',len(T),'| atributos',len(attrs),'de',len(exp),'| relaciones',len(used),'de',len(FK),'faltan',set(FK)-used,exp-attrs)

# ---------- mapa general ----------
pares=sorted({(TM[c],TM[v['p']]) for (c,_),v in FK.items() if TM[c]!=TM[v['p']]}); print(pares)
assert set(pares)=={(m,'maestra') for m in MOD if m!='maestra'}|{('contabilidad','compras'),('rrhh','contabilidad')}

W=800; g=D('maestra',W,0)
def pk(m,x,y,w,h):
    tw=min(len(TIT[m])*9+22,w-14); g.o.append(f'<path d="M{x},{y} V{y-25} H{x+tw} V{y}" fill="{COL[m]}" stroke="{INK}" stroke-width="1.3"/>'); g.rect(x,y,w,h,COL[m]); g.t(x+10,y-7,TIT[m],15.5,'bold')
def bx(t,x,y,w): g.rect(x,y,w,30,'#FFFFFF'); g.t(x+w/2,y+20,N(t),14.5,'bold','middle')
def fl(p):
    (a,b),(x,y)=p; dx=(x>a)-(x<a);dy=(y>b)-(y<b)
    g.l.append(f'<path d="M{a},{b} L{x},{y}" fill="none" stroke="{INK}" stroke-width="1.7" stroke-dasharray="7 5"/><path d="M{x-dx*11-dy*6},{y-dy*11-dx*6} L{x},{y} L{x-dx*11+dy*6},{y-dy*11+dx*6}" fill="none" stroke="{INK}" stroke-width="1.8"/>')
y=108; X=236; PW=W-20-X; pos={}
for m in ['seguridad','inventario','ventas','compras','contabilidad','rrhh']:
    r=-(-len(MOD[m])//3); h=r*38+14; pk(m,X,y,PW,h); pos[m]=(y,h)
    for j,t in enumerate(MOD[m]): bx(t,X+11+(j%3)*177,y+11+(j//3)*38,168)
    fl([(X,y+h/2),(176,y+h/2)]); y+=h+54
y-=54; H0=y-108; pk('maestra',20,108,156,H0)
st=(H0-30)/7
for j,t in enumerate(MOD['maestra']): bx(t,30,round(108+15+st*j+st/2-15),136)
for a,b in (('contabilidad','compras'),('rrhh','contabilidad')): fl([(660,pos[a][0]),(660,pos[b][0]+pos[b][1])])
tmp=[]; g.t(W/2,32,'ERP TechSupply Solutions',19,'bold','middle',to=tmp); g.t(W/2,57,'Mapa General de Clases del Dominio (42 clases)',17,'bold','middle',to=tmp)
for i,x in enumerate(['Flecha punteada: alguna clase del paquete de origen se asocia con una del paquete de destino.','Contabilidad a Compras: CuentaPagar con Recepcion. Recursos Humanos a Contabilidad: Nomina con Asiento.','Reportes no tiene clases propias: solo consulta las de otros módulos.']): g.t(20,y+26+i*20,x,13.5,f='#475569',to=tmp)
H=y+80
svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="#FFFFFF"/>'+'\n'.join(g.l+g.o+tmp)+'</svg>'
open('D-Clases-0-General-Vertical.svg','w').write(svg); png(bytestring=svg.encode(),write_to='D-Clases-0-General-Vertical.png',scale=3); print(W,H,H/W)

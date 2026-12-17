from comun import FUENTE, RAIZ, png  # rutas, tipografía y conversión a PNG
import re,glob,math
from html import escape as e
from PIL import ImageFont
P=FUENTE
FT={b:ImageFont.truetype(P%('Bold' if b else 'Regular'),100) for b in (0,1)}
tw=lambda t,s,b=0:FT[int(b)].getlength(t)*s/100
INK='#334155';GR='#475569'
class G:
    def __init__(s,w): s.w=w;s.bx=[];s.ln=[];s.tp=[]
    def t(s,x,y,t,size=13,b=0,a='middle',f='#0F172A',to=None,bg=None):
        to=s.bx if to is None else to
        if bg: w=tw(t,size,b);x0=x-w/2 if a=='middle' else x; to.append(f'<rect x="{x0-3:.1f}" y="{y-size}" width="{w+6:.1f}" height="{size+4}" fill="{bg}"/>')
        to.append(f'<text x="{x:.1f}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}" font-weight="{"bold" if b else "normal"}" text-anchor="{a}" fill="{f}">{e(t)}</text>')
    def icon(s,x,y): s.bx.append(f'<g fill="#fff" stroke="{INK}" stroke-width="1.1"><rect x="{x-17}" y="{y+5}" width="12" height="14"/><rect x="{x-20}" y="{y+8}" width="7" height="3"/><rect x="{x-20}" y="{y+13}" width="7" height="3"/></g>')
    def cont(s,x,y,w,h,name,fill): s.bx.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{INK}" stroke-width="1.3"/>'); s.t(x+10,y+17,name,14,1,'start'); s.icon(x+w,y)
    def box(s,x,y,w,h,name,lines=(),fill='#FFFFFF',size=13.5,ls=12,ic=True):
        for l in lines: assert tw(l,ls)<w-6,(name,l,tw(l,ls),w)
        s.bx.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{INK}" stroke-width="1.3"/>')
        if ic: s.icon(x+w,y)
        y0=y+h/2-len(lines)*7.5+5; s.t(x+w/2-(0 if tw(name,size,1)<w-52 or not ic else 9),y0,name,size,1)
        for i,l in enumerate(lines): s.t(x+w/2,y0+16+i*15,l,ls,f='#334155')
    def arr(s,*p):
        s.ln.append('<path d="M'+' L'.join(f'{a},{b}' for a,b in p)+f'" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        (a,b),(x,y)=p[-2:];dx=(x>a)-(x<a);dy=(y>b)-(y<b);L,H=9,4.5
        s.ln.append(f'<path d="M{x-dx*L-dy*H},{y-dy*L-dx*H} L{x},{y} L{x-dx*L+dy*H},{y-dy*L+dx*H}" fill="none" stroke="{INK}" stroke-width="1.7"/>')
    def iface(s,x,y0,y1,name,sub,m=None):
        m=m or (y0+y1)/2; s.ln.append(f'<path d="M{x},{y0} V{m-11} M{x-11},{m+2} A11,11 0 0 1 {x+11},{m+2} M{x},{m+8} V{y1}" fill="none" stroke="{INK}" stroke-width="1.6"/><circle cx="{x}" cy="{m+2}" r="6" fill="#FFFFFF" stroke="{INK}" stroke-width="1.6"/>')
        s.t(x+20,m,name,13,1,'start',to=s.tp); s.t(x+20,m+15,sub,12,0,'start',GR,to=s.tp)
    def save(s,f,title,y,foot):
        o=[]; s.t(s.w/2,24,'ERP TechSupply Solutions',18,1,to=o); s.t(s.w/2,46,title,17,1,to=o)
        for q in foot: assert tw(q,12.5)<s.w-36,(q,tw(q,12.5)); y+=17; s.t(20,y,q,12.5,0,'start',GR,to=o)
        H=round(y+10); d=f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{H}" viewBox="0 0 {s.w} {H}"><rect width="100%" height="100%" fill="#FFFFFF"/>'+'\n'.join(s.bx+s.ln+s.tp+o)+'</svg>'
        open(f+'.svg','w').write(d);png(bytestring=d.encode(),write_to=f+'.png',scale=2.5);print(f,s.w,H,'%.1f pt'%(13*min(468/s.w,600/H)))

# ================= 0. General =================
g=G(780); A='#EFF6FF';B='#F0FDF4';C='#DCFCE7'
g.cont(20,60,740,318,'Frontend: aplicación web en React (navegador)',A)
g.box(60,88,490,50,'Páginas',['Login, Tablero, Catálogos, Inventario, Compras, Ventas, Contabilidad,','RRHH, Reportes y Seguridad'] and ['Login, Tablero, Catálogos, Inventario, Compras, Ventas,','Contabilidad, RRHH, Reportes y Seguridad'])
g.box(205,164,220,62,'Componentes de interfaz',['ResourcePage, DataTable, FormModal,','LinesEditor, RoleGate, Layout'],ls=11.5,size=13)
g.box(60,262,165,50,'Sesión y permisos',['AuthProvider, canAccess'],ls=11.5)
g.box(390,262,160,50,'Hooks de datos',['useFetch, usePaged'],ls=11.5)
g.box(610,88,135,224,'Utilidades',['lib/form:','campos y validación','de formularios','','lib/format:','dinero y fechas'],ls=12)
g.box(60,336,685,32,'Cliente de la API (lib/api)')
g.arr((130,138),(130,262));g.arr((315,138),(315,164));g.arr((500,138),(500,262));g.arr((550,113),(610,113))
g.arr((425,195),(610,195));g.arr((550,287),(610,287))
g.arr((215,226),(215,262));g.arr((400,226),(400,262));g.arr((414,262),(414,226));g.arr((307,226),(307,336))
g.arr((142,312),(142,336));g.arr((470,312),(470,336));g.arr((60,113),(40,113),(40,352),(60,352))
g.iface(250,368,444,'API REST (HTTP/JSON)','/auth/login y /api/v1, con token JWT (Bearer)',m=397)
y=420; g.cont(20,y,740,412,'',B); g.bx.pop(-2); g.t(750-24,y+17,'Backend: API en FastAPI',14,1,'end')
g.box(60,444,620,44,'main',['une los routers, registra los suscriptores, CORS, errores, /health y /docs'])
g.cont(60,518,620,124,'Módulos de negocio (router, service, schemas y reglas)',C)
for i,(n,l) in enumerate([('maestra','catálogos'),('compras','órdenes y recepción'),('inventario','stock y conteos'),('ventas','pedidos y facturas'),('contabilidad','asientos y estados'),('rrhh','nómina y asistencia'),('reportes','tablero y análisis'),('seguridad','usuarios y roles')]):
    g.box(70+(i%4)*152,546+(i//4)*47,144,41,n,[l],size=13,ls=11.5)
g.cont(60,672,620,78,'Componentes reutilizables',C)
for i,(n,l) in enumerate([('crud','C-07 y C-02'),('events','C-05'),('reporting','C-03'),('auth','C-01')]): g.box(70+i*152,699,144,42,n,[l],size=13,ls=11.5)
g.box(60,780,620,42,'core',['config, conexión (pool y transacción), errores, schemas, folios, fechas y dinero'])
g.arr((370,488),(370,518));g.arr((370,642),(370,672));g.arr((250,750),(250,780));g.arr((560,780),(560,741)); g.t(566,770,'deps.py usa auth',12,0,'start',GR,to=g.tp)
g.arr((60,580),(40,580),(40,800),(60,800))
g.arr((680,474),(690,474),(690,690),(680,690)); g.arr((680,458),(705,458),(705,800),(680,800))
g.iface(250,822,884,'SQL (psycopg)','DATABASE_URL')
# auth -> Supabase
g.ln.append(f'<path d="M670,728 H725 V843 M714,856 A11,11 0 0 1 736,856 M725,862 V884" fill="none" stroke="{INK}" stroke-width="1.6"/><circle cx="725" cy="856" r="6" fill="#FFFFFF" stroke="{INK}" stroke-width="1.6"/>')
g.t(704,850,'Auth REST (HTTPS)',13,1,'end',to=g.tp);g.t(704,865,'/auth/v1',12,0,'end',GR,to=g.tp)
g.cont(20,884,530,112,'Base de datos PostgreSQL (en Supabase)','#FEF3C7')
g.box(32,912,120,72,'Tablas',['42 tablas con','RLS activado'],size=13); g.box(164,912,110,72,'Vistas',['6 vistas de','consulta'],size=13)
g.box(286,912,252,72,'Triggers',['auditoría, stock, periodo cerrado','y cuadre de asientos'],size=13)
g.box(590,884,170,112,'Supabase Auth',['servicio externo','cuentas y tokens JWT'],fill='#F3E8FF')
g.save('D-Componentes-0-General','Diagrama de Componentes del Sistema',1000,['Flecha punteada: usa a. Círculo: interfaz que ofrece un componente. Semicírculo: quien la necesita.','Los módulos y crud ejecutan su SQL con la conexión que les entrega core (get_conn).','El detalle de qué módulo usa cada componente está en la matriz de componentes reutilizables.'])

# ================= 1. Reutilizables =================
R=RAIZ+'backend/app/modules/'
M=['maestra','compras','inventario','ventas','contabilidad','rrhh','reportes','seguridad']
src={m:'\n'.join(open(f).read() for f in glob.glob(R+m+'/*.py')) for m in M}
U={}
for m in M:
    x=src[m]; crud='components.crud.router' in x
    U[m]=[ 'D' if 'components.auth' in x else 'I' if crud else '', 'D' if 'escapar_like' in x else 'I' if crud else '',
      'D' if 'components.reporting' in x else '', 'I' if re.search(r'insert into|update \w+ set',x,re.I) or 'create_schema' in x else '',
      ('P' if re.search(r'\bpublicar\(',x) else '')+('S' if re.search(r'\bsuscribir\(',x) else ''),
      'D' if 'core.schemas' in x else '', 'D' if crud else '']
for m in ('inventario','ventas','contabilidad'): assert f'from app.modules.{m} import service' in src['reportes']; U[m][2]='I'
assert 'nomina' in src['reportes'] and 'rrhh.schemas import Periodo' in src['reportes']; U['rrhh'][2]='I'; U['reportes'][5]='I'
U['seguridad'][3]='D'; assert '/auditoria' in src['seguridad']
for m in M: print(m,U[m])
k=G(780); X=[189+i*88 for i in range(7)]
cs=[('C-01','Autenticación'),('C-02','Búsqueda'),('C-03','Reportería'),('C-04','Auditoría'),('C-05','Notificaciones'),('C-06','Validación'),('C-07','CRUD')]
cc=['#F3E8FF','#CFFAFE','#FEF3C7','#E2E8F0','#FFEDD5','#FCE7F3','#DCFCE7']
k.t(20,92,'Componentes',13,1,'start');k.t(20,108,'reutilizables',13,1,'start')
Y0=190;DY=44
for x,(c,n),f in zip(X,cs,cc):
    k.bx.append(f'<rect x="{x-41}" y="66" width="82" height="62" fill="{f}" stroke="{INK}" stroke-width="1.3"/>');k.icon(x+41,66);k.t(x-8,86,c,13,1);k.t(x,112,n,11,1)
    i=X.index(x); last=max(j for j,m in enumerate(M) if U[m][i])
    k.ln.append(f'<path d="M{x},128 V141 M{x},153 V{Y0+last*DY}" stroke="{INK}" stroke-width="1.4" fill="none"/><circle cx="{x}" cy="147" r="6" fill="#FFFFFF" stroke="{INK}" stroke-width="1.6"/>')
for j,m in enumerate(M):
    yy=Y0+j*DY; k.bx.append(f'<rect x="20" y="{yy-16}" width="110" height="32" fill="#FFFFFF" stroke="{INK}" stroke-width="1.3"/>');k.icon(130,yy-16);k.t(66,yy+5,m,13,1)
    r=max(i for i in range(7) if U[m][i]); k.ln.append(f'<path d="M130,{yy} H{X[r]}" stroke="#94A3B8" stroke-width="1.2" fill="none"/>')
    for i,u in enumerate(U[m]):
        if not u: continue
        if i==4: w=34 if len(u)==2 else 20; k.tp.append(f'<rect x="{X[i]-w/2}" y="{yy-10}" width="{w}" height="20" rx="10" fill="#C2610C"/>');k.t(X[i],yy+5,'P y S' if len(u)==2 else u,12 if len(u)==1 else 10.5,1,f='#FFFFFF',to=k.tp)
        else: k.tp.append(f'<circle cx="{X[i]}" cy="{yy}" r="7" fill="{"#1D4ED8" if u=="D" else "#FFFFFF"}" stroke="#1D4ED8" stroke-width="2.2"/>')
y=Y0+7*DY+38; k.t(20,y,'Módulos que lo usan',12,1,'start')
for i,x in enumerate(X): k.t(x,y,f'{sum(1 for m in M if U[m][i])} de 8',13,1,bg='#FFFFFF')
y+=16
def leg(x,y,dr,t): k.bx.append(dr(x,y));k.t(x+16,y+4,t,12.5,0,'start')
ci=lambda f:lambda x,y:f'<circle cx="{x}" cy="{y}" r="7" fill="{f}" stroke="#1D4ED8" stroke-width="2.2"/>'
y+=12;leg(28,y,ci('#1D4ED8'),'lo usa directamente en su código');leg(400,y,ci('#FFFFFF'),'lo usa a través de otro componente o módulo')
y+=24
for x,q,t in ((28,'P','publica eventos'),(400,'S','se suscribe y reacciona a eventos')): k.bx.append(f'<rect x="{x-10}" y="{y-10}" width="20" height="20" rx="10" fill="#C2610C"/>');k.t(x,y+5,q,12,1,f='#FFFFFF');k.t(x+16,y+4,t,12.5,0,'start')
y+=24; cols=[20,150,540]
k.bx.append(f'<rect x="20" y="{y}" width="740" height="24" fill="#E2E8F0" stroke="{INK}"/>')
for c,t in zip(cols,['Componente','Interfaz que ofrece','Dónde está implementado']): k.t(c+8,y+16,t,13,1,'start')
y+=24
rows=[('C-01 Autenticación',['AuthPort: login(), crear_usuario(), eliminar_usuario()','current_user(), require_roles()'],['components/auth','(usa Supabase Auth)']),
('C-02 Búsqueda',['Parámetros q, sort, limit, offset y filtros en cada lista','condiciones(), orden(), seleccionar_pagina()'],['components/crud/queries.py']),
('C-03 Reportería',['Columna, responder()','Salidas en JSON, CSV y PDF'],['components/reporting.py']),
('C-04 Auditoría',['Automática: fn_auditar() en cada cambio','Consulta: GET /api/v1/auditoria'],['triggers trg_aud, core/deps.py','y módulo seguridad']),
('C-05 Notificaciones',['publicar(evento), suscribir(evento, función)','Avisos dentro del sistema; no envía correo ni SMS'],['components/events.py']),
('C-06 Validación',['Entrada, Salida, parcial(), Dinero, Texto','ErrorDeNegocio y reglas de cada módulo'],['core/schemas.py, core/errors.py,','schemas.py y reglas.py']),
('C-07 CRUD',['Resource, crud_router()','Rutas para listar, ver, crear, editar y eliminar'],['components/crud'])]
for (a,b,c),f in zip(rows,cc):
    k.bx.append(f'<rect x="20" y="{y}" width="130" height="40" fill="{f}" stroke="#94A3B8"/><rect x="150" y="{y}" width="390" height="40" fill="#FFFFFF" stroke="#94A3B8"/><rect x="540" y="{y}" width="220" height="40" fill="#FFFFFF" stroke="#94A3B8"/>')
    assert tw(a,12.5,1)<124,a;k.t(26,y+24,a,12.5,1,'start')
    for L,x,w in ((b,158,378),(c,548,208)):
        for q,l in enumerate(L): assert tw(l,12.5)<w,l; k.t(x,y+(17 if len(L)==2 else 24)+q*15,l,12.5,0,'start')
    y+=40
k.save('D-Componentes-1-Reutilizables','Componentes Reutilizables y los Módulos que los Usan',y+4,['C-04 y C-06 no tienen carpeta propia: se implementan en las partes indicadas en la tabla.','C-03: el módulo reportes exporta los datos de inventario, ventas, contabilidad y rrhh.'])

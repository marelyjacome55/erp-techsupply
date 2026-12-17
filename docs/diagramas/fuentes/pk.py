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

BL_,OR_,GR_='#1D4ED8','#C2610C','#64748B'
class P(G):
    def fol(s,x,y,w,h,name,lines=(),fill='#FFFFFF',cont=False):
        a=max(54,tw(name,14,1)+24) if cont else 40; th=24 if cont else 11
        s.bx.append(f'<path d="M{x},{y} V{y-th} H{x+a} V{y}" fill="{fill}" stroke="{INK}" stroke-width="1.3"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{INK}" stroke-width="1.3"/>')
        if cont: s.t(x+12,y-7,name,14,1,'start'); return
        assert tw(name,13.5,1)<w-4,(name,w)
        y0=y+h/2-len(lines)*7.5+5; s.t(x+w/2,y0,name,13.5,1)
        for i,l in enumerate(lines): assert tw(l,12)<w-6,(l,tw(l,12),w); s.t(x+w/2,y0+16+i*15,l,12,f='#334155')
    def ar(s,pts,c=INK,dash='6 4',w=1.5,head=True):
        s.ln.append('<path d="M'+' L'.join(f'{a},{b}' for a,b in pts)+f'" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
        if head:
            (a,b),(x,y)=pts[-2:];dx=(x>a)-(x<a);dy=(y>b)-(y<b);L,H=9,4.5
            s.ln.append(f'<path d="M{x-dx*L-dy*H},{y-dy*L-dx*H} L{x},{y} L{x-dx*L+dy*H},{y-dy*L+dx*H}" fill="none" stroke="{c}" stroke-width="1.8"/>')
F,B,C='#EFF6FF','#F0FDF4','#DCFCE7'
# general
g=P(780); g.fol(20,96,740,236,'Frontend (frontend/src)',fill=F,cont=True)
g.fol(36,168,190,100,'pages',['Login, Dashboard, Catálogos,','Inventario, Compras, Ventas,','Contabilidad, RRHH,','Reportes y Seguridad'])
g.fol(300,140,190,62,'components',['tablas, formularios,','ResourcePage, RoleGate']);g.fol(300,256,190,50,'hooks',['carga de datos']);g.fol(590,180,150,72,'lib',['cliente API, sesión,','permisos, formatos'])
g.ar([(226,185),(300,185)]);g.ar([(226,245),(260,245),(260,281),(300,281)]);g.ar([(130,168),(130,113),(665,113),(665,180)])
g.ar([(355,202),(355,256)]);g.ar([(430,256),(430,202)]);g.t(438,232,'avisos en pantalla',12,0,'start',GR,to=g.tp)
g.ar([(490,192),(590,192)]);g.ar([(490,281),(540,281),(540,236),(590,236)])
g.fol(20,400,740,470,'Backend (backend/app)',fill=B,cont=True)
g.fol(250,428,280,62,'main',['arranca la API, une los routers,','registra los suscriptores'])
g.ar([(665,252),(665,456),(530,456)]);g.t(655,364,'API REST (HTTP/JSON)',13,1,'end',to=g.tp)
g.fol(36,580,392,160,'modules',fill=C,cont=True)
for i,n in enumerate(['maestra','compras','inventario','ventas','contabilidad','rrhh','reportes','seguridad']): g.fol(43+(i%4)*96,608+(i//4)*70,90,42,n)
g.fol(480,580,264,160,'components',fill=C,cont=True)
for n,l,x,y in [('crud','C-07 y C-02',490,604),('events','C-05',616,604),('reporting','C-03',490,676),('auth','C-01',616,676)]: g.fol(x,y,116,48,n,[l])
g.fol(280,790,260,64,'core',['config, conexión, deps, errores,','schemas, folios, fechas, dinero'])
g.ar([(250,458),(200,458),(200,580)]);g.ar([(490,490),(490,525),(650,525),(650,580)]);g.ar([(453,490),(453,790)]);g.ar([(428,664),(480,664)])
g.ar([(345,740),(345,790)]);g.ar([(515,740),(515,790)]);g.ar([(540,826),(680,826),(680,724)]);g.t(612,844,'deps.py usa auth',12,f=GR,to=g.tp)
g.bx.append(f'<path d="M280,928 V984 A130,12 0 0 0 540,984 V928" fill="#FEF3C7" stroke="{INK}" stroke-width="1.3"/><ellipse cx="410" cy="928" rx="130" ry="12" fill="#FEF3C7" stroke="{INK}" stroke-width="1.3"/>')
g.t(410,962,'Base de datos (database)',13.5,1);g.t(410,979,'42 tablas, 6 vistas, triggers',12,f='#334155')
g.ar([(410,854),(410,916)]);g.ar([(90,740),(90,958),(280,958)]);g.ar([(710,740),(710,958),(540,958)])
g.fol(600,1010,160,46,'Supabase Auth',['servicio externo'],fill='#F3E8FF');g.ar([(732,700),(752,700),(752,1010)])
g.save('D-Paquetes-General-Vertical','Vista Lógica: Paquetes por Capas',1060,['Flecha punteada: dependencia (el origen usa al destino).','C-04 Auditoría: triggers de la base, core/deps.py y módulo seguridad (sin carpeta propia).','C-06 Validación: core/schemas.py, y schemas y reglas de cada módulo (sin carpeta propia).'])
# modulos
m=P(780); m.fol(20,96,740,626,'backend/app/modules',fill='#F8FAFC',cont=True); D,I,N='2 4','7 4','none'
m.fol(100,128,650,54,'reportes',['tablero KPI, rotación, rentabilidad, cuentas por cobrar, balanza y nómina'])
row={'rrhh':(118,['asistencia,','vacaciones','y nómina']),'contabilidad':(290,['cuentas, asientos,','mayor, balanza,','estados financieros,','presupuestos']),'compras':(462,['requisiciones,','órdenes, recepción,','devoluciones,','precios']),'inventario':(634,['existencias,','movimientos,','conteos, alertas,','análisis ABC'])}
for n,(c,l) in row.items(): m.fol(c-62,260,124,112,n,l); m.ar([(c+16,182),(c+16,260)],GR_ if n=='compras' else BL_,D if n=='compras' else I,1.8)
m.ar([(724,182),(724,548),(696,548)],BL_,I,1.8);m.ar([(742,182),(742,640)],GR_,D,1.8)
ev=lambda p:m.ar(p,OR_,N,2.2)
for a,b,t in ((180,228,'asientos'),(400,352,'asientos'),(572,524,'stock')): ev([(a,296),(b,296)]);m.t((a+b)/2,288,t,11,f=OR_,to=m.tp)
m.ar([(228,340),(180,340)],GR_,D,1.8);m.ar([(352,340),(400,340)],GR_,D,1.8);m.ar([(524,340),(572,340)],BL_,I,1.8)
m.fol(216,520,480,58,'ventas',['cotizaciones, órdenes de venta, facturas, pagos, envíos y crédito']);m.fol(56,520,130,58,'seguridad',['usuarios, roles','y auditoría'])
m.ar([(150,372),(150,470),(270,470),(270,520)],GR_,D,1.8);m.t(210,464,'comisiones',12,f=GR_,to=m.tp)
ev([(320,520),(320,372)]);m.t(328,456,'asientos',12,0,'start',OR_,to=m.tp);ev([(490,520),(490,372)]);m.t(498,456,'stock',12,0,'start',OR_,to=m.tp);m.ar([(650,520),(650,372)],BL_,I,1.8)
m.ar([(56,316),(38,316),(38,629)],GR_,D,1.8);m.ar([(255,372),(255,412),(38,412)],GR_,D,1.8,False);m.ar([(696,316),(709,316),(709,640)],GR_,D,1.8);m.ar([(440,372),(440,412),(709,412)],GR_,D,1.8,False)
for x in (38,709): m.ln.append(f'<circle cx="{x}" cy="412" r="4" fill="{GR_}"/>')
m.ar([(456,578),(456,640)],GR_,D,1.8);m.ar([(130,578),(130,640)],GR_,D,1.8)
m.fol(30,640,720,62,'maestra',['proveedores, productos, clientes, almacenes, rutas de entrega,','departamentos y empleados'],fill='#FEF3C7')
for i,(c,d,w,a,b) in enumerate([(BL_,I,1.8,'«import»','llamada directa en el código'),(OR_,N,2.2,'«evento»','va del módulo que avisa al que reacciona, mediante events (sin import)'),(GR_,D,1.8,'«usa datos»','consulta o referencia tablas del otro módulo')]):
    y=748+i*24; m.ar([(24,y),(84,y)],c,d,w);m.t(98,y+4,a,13,1,'start',c);m.t(184,y+4,b,13,0,'start')
m.save('D-Paquetes-Modulos-Vertical','Vista Lógica: Dependencias entre Módulos',806,['Las líneas que se unen en un punto comparten el mismo destino: maestra.'])
# capas
c=P(780)
def band(y,h,t,sub,f): c.bx.append(f'<rect x="20" y="{y}" width="540" height="{h}" rx="5" fill="{f}" stroke="{INK}" stroke-width="1.4"/>');c.t(36,y+24,t,15,1,'start');c.t(36,y+42,sub,12.5,0,'start',GR)
def bx(x,y,w,n,l): c.box(x,y,w,50,n,[l],ic=False)
band(66,122,'1. Presentación','React + TypeScript, en el navegador',F);bx(36,122,160,'Páginas','una por módulo');bx(210,122,160,'Componentes','tablas y formularios');bx(384,122,160,'Sesión y cliente','token JWT y API')
band(250,122,'2. API REST','FastAPI: recibe, valida y autoriza cada petición','#E0E7FF');bx(36,306,160,'router.py','rutas y código HTTP');bx(210,306,160,'schemas.py','tipos con Pydantic');bx(384,306,160,'require_roles','token y rol')
band(434,122,'3. Lógica de negocio','Python: aplica las reglas de TechSupply',C);bx(36,490,160,'service.py','transacciones');bx(210,490,160,'reglas.py','funciones puras');bx(384,490,160,'suscriptores.py','reacción a eventos')
band(618,122,'4. Persistencia','PostgreSQL en Supabase','#FEF3C7');bx(36,674,160,'42 tablas','claves, CHECK, UNIQUE');bx(210,674,160,'6 vistas','saldos calculados');bx(384,674,160,'Triggers','auditoría y cuadre')
for y,t in ((188,'HTTP/JSON con token JWT'),(372,'llamadas a funciones de Python'),(556,'SQL parametrizado (psycopg)')): c.ar([(290,y),(290,y+62)],INK,N,1.8);c.t(302,y+36,t,12.5,0,'start',GR,to=c.tp)
c.bx.append(f'<rect x="600" y="250" width="160" height="306" rx="5" fill="#F3E8FF" stroke="{INK}" stroke-width="1.4"/>');c.t(680,274,'Componentes',14,1);c.t(680,291,'reutilizables',14,1)
for i,n in enumerate(['C-01 Autenticación','C-02 Búsqueda','C-03 Reportería','C-04 Auditoría','C-05 Notificaciones','C-06 Validación','C-07 CRUD']): c.t(612,322+i*33,n,13,0,'start')
for y in (311,495): c.ar([(560,y),(600,y)])
c.ar([(680,556),(680,679),(560,679)])
c.save('D-Capas','Arquitectura en Capas',744,['Flecha continua: cada capa solo llama a la inferior. Flecha punteada: usa los componentes reutilizables.','Los catálogos no pasan por la capa 3: la API los atiende con C-07, que ejecuta el SQL directamente.'])

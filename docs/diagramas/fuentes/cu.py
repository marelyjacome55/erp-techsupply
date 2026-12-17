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

import docx
cat={r.cells[0].text[3:]:r.cells[1].text for r in docx.Document(RAIZ+'docs/srs/TS-SRS.docx').tables[6].rows[1:]}
COL=dict(Usuario='#475569',Administrador='#B91C1C',Gerente='#1D4ED8',Comprador='#C2610C',Almacenista='#15803D',Vendedor='#7E22CE',Contador='#0E7490',RRHH='#BE185D',Supabase='#334155')
FULL={'Usuario':'Usuario del ERP','Supabase':'Supabase Auth'}
used=set()
def wrap(t,w,size):
    out=[''];
    for p in t.split():
        c=(out[-1]+' '+p).strip()
        if tw(c,size)<=w: out[-1]=c
        else: out.append(p)
    return out
class U(G):
    def __init__(s,w): super().__init__(w); s.cu={}; s.ed=[]
    def pack(s,x,y,w,h,name,fill,ext=False,pos='tl'):
        s.bx.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="{INK}" stroke-width="1.3"{" stroke-dasharray=%s"%chr(34)+"3 3"+chr(34) if ext else ""}/>'); s.t(x+w-12 if pos=='tr' else x+12,y+h-10 if pos=='bl' else y+19,name,14,1,'end' if pos=='tr' else 'start')
    def oval(s,k,x,y,w=196,h=66,name=None,head=None,ext=False,size=13):
        s.cu[k]=(x,y,w/2,h/2)
        if not ext and head is None: used.add(k)
        L=wrap(name or cat[k],w*.80,size); n=len(L)+1
        s.tp.append(f'<ellipse cx="{x}" cy="{y}" rx="{w/2}" ry="{h/2}" fill="{"#F1F5F9" if ext else "#FFFFFF"}" stroke="{INK}" stroke-width="1.5"/>')
        y0=y-(n-1)*7.5+4.5
        s.t(x,y0,head or 'CU-'+k,12.5 if head is None else 14.5,1,to=s.tp)
        for i,l in enumerate(L): s.t(x,y0+15.5+i*15,l,size,to=s.tp)
    def actor(s,n,x,y,ks,side='l',r=1):
        c=COL[n]; s.tp.append(f'<g fill="#FFFFFF" stroke="{c}" stroke-width="2"><circle cx="{x}" cy="{y-19}" r="7.5"/><path d="M{x},{y-11} V{y+7} M{x-13},{y-4} H{x+13} M{x},{y+7} L{x-10},{y+21} M{x},{y+7} L{x+10},{y+21}" fill="none"/></g>')
        L=FULL.get(n,n).split(' ',1) if tw(FULL.get(n,n),13,1)>96 else [FULL.get(n,n)]
        for i,l in enumerate(L): s.t(x,y+36+i*14,l,13,1,f=c,to=s.tp)
        for k in ks:
            a=(x+(19 if side=='l' else -19),y-2); q=s.edge(k,a); s.ln.append(f'<path d="M{a[0]},{a[1]} L{q[0]:.1f},{q[1]:.1f}" stroke="{c}" stroke-width="1.7" fill="none"/>')
    def edge(s,k,p):
        x,y,a,b=s.cu[k]; dx,dy=p[0]-x,p[1]-y; t=1/math.sqrt((dx/a)**2+(dy/b)**2); return x+dx*t,y+dy*t
    def rel(s,a,b,kind,at=.5,off=(0,0),label=True,extra=None,anchor='middle',pq=None):
        A,B=s.cu[a],s.cu[b]; p=s.edge(a,B[:2]); q=s.edge(b,A[:2]); p,q=pq or (p,q); d=math.dist(p,q); ux,uy=(q[0]-p[0])/d,(q[1]-p[1])/d
        s.ln.append(f'<path d="M{p[0]:.1f},{p[1]:.1f} L{q[0]:.1f},{q[1]:.1f}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 4" fill="none"/><path d="M{q[0]-ux*10-uy*5:.1f},{q[1]-uy*10+ux*5:.1f} L{q[0]:.1f},{q[1]:.1f} L{q[0]-ux*10+uy*5:.1f},{q[1]-uy*10-ux*5:.1f}" stroke="{INK}" stroke-width="1.7" fill="none"/>')
        if label:
            x=p[0]+(q[0]-p[0])*at+off[0]; y=p[1]+(q[1]-p[1])*at+off[1]
            for i,l in enumerate([f'«{kind}»']+([extra] if extra else [])): s.t(x,y+4+i*14,l,12,0,anchor,to=s.tp,bg='#FFFFFF' if anchor=='middle' and off==(0,0) else None)
BL,GN,AM,LI,RO,CY,GY='#EFF6FF','#F0FDF4','#FFFBEB','#F5F3FF','#FFF1F2','#ECFEFF','#FFFFFF'
ADM='El Administrador puede ejecutar todos los casos de uso.'
REP='Un mismo actor puede aparecer dos veces para evitar cruces de líneas.'
PRE='Todos los casos de uso requieren haber iniciado sesión (CU-00).'
# --- 0 general ---
g=U(780); g.pack(236,62,308,690,'Sistema ERP',BL)
mods=[('Ventas','09, 10, 11, 21 y 22'),('Compras','03, 04, 05 y 19'),('Inventario','06, 07, 08 y 20'),('Gestión Maestra','01 y 02'),('Reportería','24 y 25'),('Recursos Humanos','15 y 16'),('Contabilidad','12, 13, 14 y 23'),('Seguridad','00, 17 y 18')]
for i,(m,c) in enumerate(mods): g.oval(m,390,124+i*82,236,66,'CU-'+c,m)
assert sorted(re.findall(r'\d\d',' '.join(c for _,c in mods)))==sorted(cat)
V,C,I,M,R,H,K,S=[m for m,_ in mods]
def lanes(L,side):
    n=len(L)
    for j,(a,y,ks) in enumerate(L):
        X=66 if side=='l' else 714; g.actor(a,X,y,[]); c=COL[a]; sg=1 if side=='l' else -1
        bx=X+sg*(72+j*13); ax=X+sg*19; ya=y-2; off=(j-(n-1)/2)*(11 if n<5 else 10); ys=[]
        for k in ks:
            ox,oy,A,B_=g.cu[k]; yy=oy+off; ys.append(yy); ex=ox-sg*A*math.sqrt(1-(off/B_)**2)
            g.ln.append(f'<path d="M{bx},{yy} H{ex:.1f}" stroke="{c}" stroke-width="1.8"/><circle cx="{bx}" cy="{yy}" r="3" fill="{c}"/>')
        g.ln.append(f'<path d="M{ax},{ya} H{bx} M{bx},{min(ys+[ya])} V{max(ys+[ya])}" stroke="{c}" stroke-width="1.8" fill="none"/><circle cx="{bx}" cy="{ya}" r="3" fill="{c}"/>')
lanes([('Vendedor',167,[V,M]),('Comprador',290,[C,I,M]),('Almacenista',413,[V,C,I,M,R]),('Usuario',618,[V,C,I,M,S])],'l')
lanes([('Gerente',167,[V,C,R,H,K,S]),('Contador',290,[V,R,H,K,S]),('RRHH',413,[M,R,H]),('Administrador',558,[S]),('Supabase',669,[S])],'r')
g.pack(20,772,740,210,'Jerarquía de actores: cada rol hereda lo que puede hacer el Usuario del ERP',GY)
g.actor('Usuario',390,826,[]); names=['Vendedor','Comprador','Almacenista','Gerente','Contador','RRHH','Administrador']; xs=[78+i*104 for i in range(7)]
g.ln.append(f'<path d="M390,881 l-8,13 h16 z" fill="#FFFFFF" stroke="{INK}" stroke-width="1.5"/><path d="M390,894 V900 M{xs[0]},900 H{xs[-1]} '+' '.join(f'M{x},900 V908' for x in xs)+f'" stroke="{INK}" stroke-width="1.5" fill="none"/>')
for n,x in zip(names,xs): g.actor(n,x,930-2+6,[])
g.save('D-CasosUso-0-General','Diagrama General de Casos de Uso',988,['Cada óvalo agrupa los casos de uso de un módulo; se detallan en los diagramas 1 a 5. '+'Línea de color: el actor participa.','Triángulo: herencia. El Usuario del ERP inicia sesión y consulta los catálogos e información general.','El punto une las líneas de un mismo actor; donde no hay punto, solo se cruzan.',ADM])
# --- 1 seguridad y maestra ---
g=U(780); g.pack(200,62,380,352,'Seguridad',RO); g.pack(200,430,380,250,'Gestión Maestra',BL,pos='tr')
for k,y in (('18',132),('17',240),('00',350),('02',500),('01',618)): g.oval(k,390,y,240,72)
g.actor('Administrador',75,186,['18','17']);g.actor('Usuario',75,415,['00','02']);g.actor('Comprador',75,520,['01']);g.actor('Almacenista',75,610,['01']);g.actor('Vendedor',75,700,['01'])
g.actor('Gerente',705,110,['18'],'r');g.actor('Contador',705,205,['18'],'r');g.actor('Supabase',705,320,['17','00'],'r');g.actor('RRHH',705,618,['01'],'r')
g.save('D-CasosUso-1-Seguridad-Maestra','Casos de Uso: Seguridad y Gestión Maestra',742,['Supabase Auth es un servicio externo: valida las cuentas y emite los tokens de sesión.','CU-01: cada rol edita solo los catálogos de su área. CU-02: los empleados solo los ven RRHH, gerente y contador.',PRE+' '+ADM])
# --- 2 compras inventario ---
g=U(780); g.pack(250,62,280,104,'Contabilidad',GY,1); g.pack(125,184,530,270,'Compras',AM); g.pack(125,470,530,290,'Inventario',GN,pos='bl')
g.oval('13',390,122,210,66,ext=True)
for k,x,y in (('04',240,256),('19',540,256),('03',240,390),('05',540,390),('08',240,548),('06',540,548),('20',240,696),('07',540,696)): g.oval(k,x,y,192,74)
g.rel('05','13','include',.3,pq=((460,369),(392,156)));g.rel('05','06','include',.5);g.rel('03','06','extend',.40);g.rel('08','06','extend',.5,(0,-14));g.rel('06','07','extend',.5)
g.actor('Gerente',60,215,['04']);g.actor('Comprador',60,345,['04','03','08']);g.actor('Almacenista',60,490,['03','08']);g.actor('Usuario',60,690,['20'])
g.actor('Usuario',720,250,['19'],'r');g.actor('Comprador',720,365,['05'],'r');g.actor('Almacenista',720,520,['05','06','07'],'r')
g.save('D-CasosUso-2-Compras-Inventario','Casos de Uso: Compras e Inventario',766,['«include»: siempre se ejecuta. CU-05 registra el movimiento de stock y su asiento contable.','«extend»: ocurre bajo una condición. CU-03 y CU-08 se activan solos si el stock baja del punto de reorden;','CU-06 se ejecuta desde CU-07 cuando el conteo tiene diferencias. Recuadro punteado: pertenece a otro módulo.',PRE+' '+ADM,REP])
# --- 3 ventas ---
g=U(780); g.pack(125,62,530,470,'Ventas',LI); g.pack(125,570,245,134,'Inventario',GY,1,'bl'); g.pack(410,570,245,134,'Contabilidad',GY,1,'bl')
for k,x,y in (('09',240,136),('21',540,136),('10',240,300),('22',540,300),('11',240,460)): g.oval(k,x,y,192,74)
g.oval('06',240,632,192,66,ext=True); g.oval('13',540,632,200,66,ext=True)
g.rel('09','21','include');g.rel('10','13','include',.38);g.rel('22','13','include',.38);g.rel('11','06','include',.45);g.rel('11','13','include',.42)
g.actor('Vendedor',60,150,['09','10']);g.actor('Contador',60,250,['10']);g.actor('Gerente',60,345,['10']);g.actor('Vendedor',60,440,['11']);g.actor('Almacenista',60,535,['11'])
g.actor('Usuario',720,130,['21'],'r');g.actor('Vendedor',720,255,['22'],'r');g.actor('Contador',720,360,['22'],'r')
g.save('D-CasosUso-3-Ventas','Casos de Uso: Ventas',710,['«include»: siempre se ejecuta. CU-09 valida el crédito al crear la orden; CU-10, CU-11 y CU-22 generan','su asiento contable, y CU-11 registra la salida de stock. Recuadro punteado: pertenece a otro módulo.','CU-10: el gerente solo consulta las cuentas por cobrar. CU-21: cualquier usuario puede consultar el crédito.','CU-09 aparta stock; si el disponible baja del punto de reorden, se activan CU-03 y CU-08 (diagrama 2).',PRE+' '+ADM,REP])
# --- 4 contabilidad ---
g=U(780); g.pack(125,62,530,340,'Contabilidad',CY)
for k,x,y in (('12',240,142),('23',540,142),('14',240,320),('13',540,320)): g.oval(k,x,y,192,78)
g.pack(40,500,700,122,'Operaciones de otros módulos que generan asientos',GY,1,'bl')
for i,(k,n) in enumerate([('05','Recepción'),('10','Facturación'),('11','Despacho'),('22','Cobro'),('16','Nómina')]): g.oval(k,112+i*139,548,124,62,n,ext=True)
g.rel('14','13','include',.5,(0,-14))
for k in ('05','10','11','22','16'): g.rel(k,'13','include',label=False)
g.t(388,446,'«include»',12,0,to=g.tp,bg='#FFFFFF'); g.t(614,446,'«include»',12,0,'start',to=g.tp)
for x,s_,ks in ((60,'l',['12','14']),(720,'r',['23','13'])): g.actor('Contador',x,180,ks,s_); g.actor('Gerente',x,300,ks,s_)
g.save('D-CasosUso-4-Contabilidad','Casos de Uso: Contabilidad',628,['«include»: siempre se ejecuta. Los asientos automáticos se crean junto con la operación que los origina.','CU-05 incluye recepciones y devoluciones; CU-14 genera el asiento al pagar a un proveedor.','El gerente consulta los cuatro casos de uso y edita presupuestos (CU-12); el contador registra y modifica.',PRE+' '+ADM,REP])
# --- 5 rrhh reportes ---
g=U(780); g.pack(400,62,255,108,'Contabilidad',GY,1); g.pack(125,196,530,170,'Recursos Humanos',RO); g.pack(125,384,530,190,'Reportería',AM)
g.oval('13',540,126,200,66,ext=True)
for k,x,y in (('15',240,290),('16',540,290),('25',240,488),('24',540,488)): g.oval(k,x,y,192,74)
g.rel('16','13','include',.62)
g.actor('RRHH',60,240,['15']);g.actor('Gerente',60,370,['15','25']);g.actor('Contador',60,500,['25'])
g.actor('RRHH',720,235,['16','24'],'r');g.actor('Gerente',720,335,['16','24'],'r');g.actor('Contador',720,435,['16','24'],'r');g.actor('Almacenista',720,535,['24'],'r')
g.save('D-CasosUso-5-RRHH-Reporteria','Casos de Uso: Recursos Humanos y Reportería',590,['«include»: siempre se ejecuta. Al generar la nómina se crea su asiento contable.','CU-15: RRHH registra la asistencia y las solicitudes; RRHH y el gerente aprueban las vacaciones.','CU-16: solo RRHH genera la nómina; el gerente y el contador la consultan.','CU-24: el almacenista exporta solo la rotación de inventario y RRHH solo la nómina.',PRE+' '+ADM,REP])
print('cubiertos',len(used),'de',len(cat),set(cat)-used)

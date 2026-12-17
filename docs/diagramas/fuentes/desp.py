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

class D(G):
    def node(s,x,y,w,h,st,name,fill,size=14.5,L=False):
        d=10; s.bx.append(f'<path d="M{x},{y} l{d},-{d} h{w} v{h} l-{d},{d} M{x+w},{y} l{d},-{d}" fill="#CBD5E1" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{INK}" stroke-width="1.3"/>')
        assert tw(name,size,1)<w-14,(name); X=x+14 if L else x+w/2; a='start' if L else 'middle'; s.t(X,y+17,f'«{st}»',12,0,a,GR); s.t(X,y+35,name,size,1,a)
    def art(s,x,y,w,h,name,lines):
        s.bx.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FFFFFF" stroke="{INK}" stroke-width="1.1"/><path d="M{x+w-18},{y+5} h8 l5,5 v11 h-13 z M{x+w-10},{y+5} v5 h5" fill="#FFFFFF" stroke="{INK}" stroke-width="1"/>')
        assert tw(name,13,1)<w-44,name
        y0=y+h/2-len(lines)*7.5+5; s.t(x+w/2,y0,name,13,1)
        for i,l in enumerate(lines): assert tw(l,12)<w-10,(l,tw(l,12),w); s.t(x+w/2,y0+16+i*15,l,12,f='#334155')
    def com(s,pts,x,y,a,ls):
        s.ln.append('<path d="M'+' L'.join(f'{p},{q}' for p,q in pts)+f'" fill="none" stroke="{INK}" stroke-width="1.7"/>')
        for i,l in enumerate(ls): s.t(x,y+i*15,l,13 if i==0 else 12,i==0,a,'#0F172A' if i==0 else GR,to=s.tp)
    def band(s,y,t,c,f):
        s.bx.append(f'<rect x="20" y="{y}" width="740" height="28" rx="5" fill="{f}" stroke="{c}" stroke-width="1.5"/>'); assert tw(t,13.5,1)<725; s.t(390,y+19,t,13.5,1,f=c)
A,B,V,S1,N='#EFF6FF','#DCFCE7','#E0E7FF','#FEF3C7','#F8FAFC'
def supabase(g,y,pgname,pgl,extra):
    g.node(20,y,730,178,'nube','Supabase (servicio externo en Internet)',N,15,True)
    g.node(40,y+54,410,106,'base de datos','PostgreSQL','#FEF3C7'); g.art(52,y+96,190,54,pgname,pgl); g.art(250,y+96,188,54,*extra)
    g.node(490,y+54,230,106,'servicio','Supabase Auth','#F3E8FF'); g.art(502,y+96,206,54,'Cuentas de usuario',['emite los tokens JWT'])
# ---------- local ----------
g=D(780); g.band(58,'IMPLEMENTACIÓN REAL: el sistema se ejecuta y se presenta en local','#166534','#DCFCE7')
g.node(20,108,730,404,'dispositivo','Computadora del equipo',N,15,True)
g.node(40,164,690,94,'entorno de ejecución','Navegador web',A); g.art(230,206,310,44,'Aplicación web del ERP',['React 18, ejecutándose en el navegador'])
g.com([(200,258),(200,320)],190,284,'end',['HTTP, puerto 5173','descarga la aplicación'])
g.com([(570,258),(570,320)],560,284,'end',['HTTP/JSON, puerto 8000','peticiones con token JWT'])
g.node(40,330,320,164,'entorno de ejecución','Node.js: servidor Vite',V); g.art(52,374,296,50,'frontend/',['código React y TypeScript']); g.art(52,432,296,50,'frontend/.env',['VITE_API_URL: dirección de la API'])
g.node(400,330,330,164,'entorno de ejecución','Python: servidor Uvicorn',B); g.art(412,374,306,50,'backend/app',['API REST en FastAPI']); g.art(412,432,306,50,'backend/.env',['conexión, llaves y CORS'])
g.com([(430,494),(430,636)],420,545,'end',['SQL por TCP, puerto 5432','psycopg, con pool de conexiones'])
g.com([(660,494),(660,636)],650,545,'end',['HTTPS, puerto 443','/auth/v1'])
supabase(g,592,'Esquema del ERP',['42 tablas, 6 vistas','y triggers'],('Scripts database/',['ejecutados en el editor','SQL de Supabase']))
g.save('D-Despliegue-0-Local','Diagrama de Despliegue: Entorno Local',780,['Caja con volumen: equipo, servicio o programa que ejecuta. Hoja: archivos o datos que contiene.','Línea: comunicación, con su protocolo y puerto.','Se requiere Internet: la base de datos y las cuentas de usuario están en Supabase, no en la computadora.'])
# ---------- producción ----------
g=D(780); g.band(58,'PROPUESTA: así se desplegaría en la empresa. No está implementado.','#9A3412','#FFEDD5')
for i,(n,l) in enumerate([('Oficina central',['en el navegador: gerencia,','contabilidad y RRHH']),('Almacén logístico',['en el navegador: inventario,','recepción y envíos']),('Oficina comercial',['en el navegador: ventas,','cobros y clientes'])]):
    x=20+i*250; g.node(x,108,230,116,'computadoras',n,A); g.art(x+12,150,206,64,'Aplicación web',l)
    g.ln.append(f'<path d="M{x+115},224 V244" stroke="{INK}" stroke-width="1.7"/>')
g.ln.append(f'<path d="M135,244 H635" stroke="{INK}" stroke-width="1.7"/>')
g.com([(420,244),(420,342)],430,264,'start',['HTTPS, puerto 443','aplicación web y API, por Internet'])
g.node(20,296,560,338,'servidor','Servidor de aplicación (Linux, en la nube)',N,15,True)
g.node(40,350,520,112,'servidor web','Nginx',V); g.art(52,392,244,60,'dist/',['aplicación React compilada','(npm run build)']); g.art(304,392,244,60,'Configuración del sitio',['certificado TLS; envía /api/v1,','/auth y /health a la API'])
g.com([(300,462),(300,504)],310,484,'start',['HTTP interno, puerto 8000'])
g.node(40,512,520,108,'entorno de ejecución','Python: Uvicorn con varios procesos',B); g.art(52,554,244,56,'backend/app',['API REST en FastAPI']); g.art(304,554,244,56,'Variables de entorno',['conexión, llaves y CORS'])
g.node(620,366,130,92,'servicio','Monitor',N); g.t(685,420,'revisa /health',12,f='#334155'); g.t(685,436,'por HTTPS (443)',12,f='#334155')
g.ln.append(f'<path d="M570,412 H620" stroke="{INK}" stroke-width="1.7"/>')
g.com([(370,620),(370,758)],360,664,'end',['SQL con TLS, puerto 5432','pool de conexiones'])
g.com([(540,620),(540,758)],550,664,'start',['HTTPS, puerto 443','/auth/v1'])
supabase(g,714,'Esquema del ERP',['42 tablas, 6 vistas','y triggers'],('Respaldos',['copia diaria','automática']))
g.save('D-Despliegue-1-Propuesta','Diagrama de Despliegue: Producción (Propuesta)',902,['Caja con volumen: equipo, servicio o programa que ejecuta. Hoja: archivos o datos que contiene.','Se usa la misma aplicación que en local: cambian el servidor y la configuración.','Para 200 usuarios se aumentan los procesos de Uvicorn y el pool (hoy, máximo 5 conexiones por proceso).'])

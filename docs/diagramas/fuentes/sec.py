from comun import FUENTE, RAIZ, png  # rutas, tipografía y conversión a PNG
import re
from html import escape as e
from PIL import ImageFont
P=FUENTE; F={}
def tw(t,s=13,b=False):
    k=(b,); F.setdefault(k,ImageFont.truetype(P%('Bold' if b else 'Regular'),100)); return F[k].getlength(t)*s/100
def wrap(t,w,s=13,b=False):
    toks=[]
    for p in t.split(' '):
        if tw(p,s,b)<=w: toks.append((p,' '))
        else:
            q=[z for z in re.split(r'(?<=[_/])|(?<=[a-z]\.)(?=[a-z])',p) if z]; toks+=[(x,'') for x in q[:-1]]+[(q[-1],' ')]
    L=[];c=''
    for x,sep in toks:
        if c and tw((c+x).strip(),s,b)>w: L.append(c.strip());c=''
        c+=x+sep
    return L+[c.strip()]
INK='#334155';CC={'ui':'#DBEAFE','mod':'#DCFCE7','ev':'#FFEDD5','db':'#FEF3C7','ext':'#F3E8FF'}
class Seq:
    def __init__(s,f,title,parts,W=820):
        s.f,s.title,s.W=f,title,W; s.x={};s.parts=parts;s.n=0;s.y=128;s.bg=[];s.l=[];s.t=[];s.act={};s.bars=[];s.fr=[]
        for i,k,n,sub,x in parts: s.x[i]=x
    def tx(s,x,y,t,size=13,b=False,a='start',f='#0F172A',it=False,box=False,to=None):
        to=s.t if to is None else to
        if box:
            w=tw(t,size,b); x0=x if a=='start' else x-w/2 if a=='middle' else x-w
            s.bg.append(f'<rect x="{x0-2:.1f}" y="{y-size+1}" width="{w+4:.1f}" height="{size+2}" fill="#FFFFFF"/>')
        to.append(f'<text x="{x:.1f}" y="{y}" font-family="Arial, Helvetica, sans-serif" font-size="{size}"{" font-weight=%sbold%s"%(chr(34),chr(34)) if b else ""}{" font-style=%sitalic%s"%(chr(34),chr(34)) if it else ""} text-anchor="{a}" fill="{f}">{e(t)}</text>')
    def sec(s,t):
        s.y+=5; s.l.append(f'<rect x="10" y="{s.y}" width="{s.W-20}" height="22" fill="#E2E8F0" stroke="#94A3B8"/>'); s.tx(20,s.y+16,t,14,True,to=s.l); s.y+=26
    def ref(s,a,b,t):
        x0,x1=s.x[a]-40,s.x[b]+36; s.l.append(f'<rect x="{x0}" y="{s.y}" width="{x1-x0}" height="22" fill="#FFFFFF" stroke="{INK}"/><path d="M{x0},{s.y} h36 v10 l-8,8 h-28 z" fill="#F1F5F9" stroke="{INK}"/>')
        s.tx(x0+6,s.y+13,'ref',12,True,to=s.l); s.tx((x0+x1)/2+10,s.y+15,t,13,a='middle',to=s.l); s.y+=27
    def m(s,a,b,t,k='call',keep=False):
        s.n+=1; t=f'{s.n}.\u00a0{t}'
        xa,xb=s.x[a],s.x[b]
        if a==b:
            L=wrap(t,s.selfw if hasattr(s,'selfw') else 200); y=s.y+6
            s.l.append(f'<path d="M{xa+5},{y} h24 v18 h-18" fill="none" stroke="{INK}" stroke-width="1.4"/>'); s.head(xa+6,y+18,-1,True)
            for i,q in enumerate(L): s.tx(xa+36,y+6+i*15,q,box=True)
            s.y+=max(30,len(L)*15+8); return
        d=1 if xb>xa else -1; span=abs(xb-xa)-18; L=wrap(t,span); 
        for i,q in enumerate(L): s.tx((xa+xb)/2,s.y+12+i*14,q,a='middle',box=True)
        y=s.y+len(L)*14+5; 
        dash=' stroke-dasharray="6 4"' if k=='ret' else ''
        s.l.append(f'<path d="M{xa+5*d},{y} H{xb-5*d}" stroke="{INK}" stroke-width="1.4" fill="none"{dash}/>'); s.head(xb-5*d,y,d,k!='ret')
        kind={p[0]:p[1] for p in s.parts}
        if k=='call':
            if kind[b]=='db': s.bars.append((b,y-2,y+7))
            elif b not in s.act and kind[b]!='actor': s.act[b]=y-2
        elif a in s.act and not keep: s.bars.append((a,s.act.pop(a),y+3))
        s.y=y+6
    def end(s,*ps):
        for p in ps:
            if p in s.act: s.bars.append((p,s.act.pop(p),s.y))
        s.y+=2
    def head(s,x,y,d,full):
        s.t.append(f'<path d="M{x-d*9},{y-4.5} L{x},{y} L{x-d*9},{y+4.5}{" Z" if full else ""}" fill="{INK if full else "none"}" stroke="{INK}" stroke-width="1.4"/>')
    def open(s,kind,guard,a,b,pa=34,pb=34):
        s.y+=4; x0,x1=s.x[a]-pa,s.x[b]+pb; s.fr.append([kind,x0,x1,s.y,[]]); w=tw(kind,12,True)+16
        s.t.append(f'<path d="M{x0},{s.y} h{w} v10 l-8,8 h-{w-8} z" fill="#F1F5F9" stroke="{INK}"/>'); s.tx(x0+6,s.y+13,kind,12,True); s.tx(x0+w+8,s.y+14,f'[{guard}]',12.5,True,f='#475569',box=True); s.y+=19
    def els(s,guard):
        f=s.fr[-1]; s.y+=3; f[4].append(s.y); s.tx(f[1]+12,s.y+14,f'[{guard}]',12.5,True,f='#475569',box=True); s.y+=18
    def close(s):
        k,x0,x1,y0,D=s.fr.pop(); s.y+=3
        s.l.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{s.y-y0}" fill="none" stroke="#64748B" stroke-width="1.3"/>')
        for d in D: s.l.append(f'<path d="M{x0},{d} H{x1}" stroke="#64748B" stroke-dasharray="7 5"/>')
        s.y+=5
    def note(s,a,b,t,pa=30,pb=34):
        x0,x1=s.x[a]-pa,s.x[b]+pb; L=wrap(t,x1-x0-22,12.5); h=len(L)*15+10; y=s.y+2
        s.t.append(f'<path d="M{x0},{y} H{x1-10} L{x1},{y+10} V{y+h} H{x0} Z M{x1-10},{y} v10 h10" fill="#FEF9C3" stroke="{INK}"/>')
        for i,q in enumerate(L): s.tx(x0+8,y+16+i*15,q,12.5)
        s.y=y+h+4
    def save(s,foot=()):
        assert not s.fr and not s.act,(s.fr,s.act); Y=s.y+4; o=[]
        s.tx(s.W/2,24,'ERP TechSupply Solutions',18,True,'middle',to=o); s.tx(s.W/2,46,s.title,17,True,'middle',to=o)
        for i,k,n,sub,x in s.parts:
            o.append(f'<path d="M{x},122 V{Y}" stroke="#94A3B8" stroke-width="1.2" stroke-dasharray="4 4"/>')
            if k=='actor':
                o.append(f'<g stroke="{INK}" stroke-width="1.6" fill="none"><circle cx="{x}" cy="66" r="8"/><path d="M{x},74 V92 M{x-12},80 H{x+12} M{x},92 l-9,12 M{x},92 l9,12"/></g>'); s.tx(x,119,n,13,True,'middle',to=o)
            else:
                w=max(tw(n,13.5,True),max(tw(q,11.5) for q in sub.split('\n')))+14
                o.append(f'<rect x="{x-w/2:.1f}" y="62" width="{w:.1f}" height="60" fill="{CC[k]}" stroke="{INK}" stroke-width="1.3"/>'); q=sub.split('\n'); y0=88 if len(q)==1 else 81
                s.tx(x,y0,n,13.5,True,'middle',to=o)
                for j,z in enumerate(q): s.tx(x,y0+17+j*14,z,11.5,a='middle',f='#475569',to=o)
        for p,a,b in s.bars: o.append(f'<rect x="{s.x[p]-5}" y="{a}" width="10" height="{b-a}" fill="#FFFFFF" stroke="{INK}"/>')
        y=Y+18; ft=[]
        for t in list(foot)+['Flecha continua: llamada síncrona. Flecha punteada: respuesta.']:
            for q in wrap(t,s.W-40,12.5): s.tx(20,y,q,12.5,f='#475569',to=ft); y+=16
        H=round(y); d=f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.W}" height="{H}" viewBox="0 0 {s.W} {H}"><rect width="100%" height="100%" fill="#FFFFFF"/>'+'\n'.join(o+s.l+s.bg+s.t+ft)+'</svg>'
        open(s.f+'.svg','w').write(d); png(bytestring=d.encode(),write_to=s.f+'.png',scale=2.5); print(s.f,s.W,H,'%.1f pt'%(13*min(468/s.W,600/H)))
REF='Verificar sesión y rol (D-Secuencia-0)'
ONE='Todo lo que ocurre antes del COMMIT es una sola transacción: si algo falla, se revierte completo.'

# 0 ------------------------------------------------
s=Seq('D-Secuencia-0-Autenticacion','Secuencia: Inicio de Sesión y Control de Acceso',[('u','actor','Usuario','',45),('f','ui','Frontend','React',185),('a','mod','auth (C-01)','router + security',400),('s','ext','Supabase Auth','servicio externo',590),('d','db','Base de datos','PostgreSQL',745)])
s.sec('1. Iniciar sesión')
s.m('u','f','Correo y contraseña'); s.m('f','a','POST /auth/login'); s.m('a','s','login(): validar credenciales')
s.open('alt','credenciales correctas','u','s',33,60); s.m('s','a','access_token (JWT)','ret'); s.m('a','f','200 access_token','ret',keep=True)
s.m('f','f','Guardar token en sessionStorage')
s.els('credenciales incorrectas'); s.m('s','a','400 / 401 / 422','ret'); s.m('a','f','401 Correo o contraseña incorrectos','ret'); s.m('f','u','Mostrar el error','ret',keep=True); s.close()
s.sec('2. Verificar sesión y rol (en cada petición protegida)')
s.m('f','a','Petición a /api/v1/... con Authorization: Bearer token'); s.m('a','a','decode_token(): firma, vigencia y audiencia')
s.note('a','d','La llave pública de Supabase (JWKS) se descarga una vez y queda en caché.',-30)
s.open('alt','token inválido o vencido','f','d',60,46); s.m('a','f','401: el frontend cierra la sesión','ret',keep=True)
s.els('token válido'); s.m('a','d','Consultar si el usuario está activo y sus roles'); s.m('d','a','email, activo, roles','ret')
s.open('alt','usuario inactivo o sin el rol requerido','f','d',52,38); s.m('a','f','403 Sin permiso','ret',keep=True)
s.els('usuario activo con un rol permitido'); s.selfw=330; s.m('a','a','get_conn() en core/deps: abre la transacción y registra al usuario para la auditoría')
s.m('a','f','Ejecuta la operación y responde','ret'); s.close(); s.close(); s.end('f')
s.save(['El administrador siempre tiene acceso. Los permisos se controlan por rol.'])

# 1 ------------------------------------------------
s=Seq('D-Secuencia-1-Compra-Orden','Secuencia: Compra (1 de 2) - Requisición y Orden',[('u','actor','Usuario','',45),('f','ui','Frontend','React',165),('c','mod','Compras','router + service\n+ suscriptores',385),('e','ev','events (C-05)','bus de eventos',545),('i','mod','Inventario','service',665),('d','db','Base de datos','PostgreSQL',765)])
s.x['e']=518; s.x['i']=645; s.x['d']=760
s.parts=[(a,b,c,d,s.x[a]) for a,b,c,d,_ in s.parts]
s.sec('1. Requisición automática (cuando cambia el stock)')
s.m('i','e','publicar stock.cambiado'); s.m('e','c','al_cambiar_stock()'); s.m('c','d','Consultar stock disponible y punto de reorden')
s.open('opt','disponible menor al punto de reorden','c','d',40,40); s.m('c','d','INSERT requisicion (pendiente) y alerta (stock_bajo)'); s.close(); s.end('c','e','i')
s.sec('2. Emitir la orden (rol comprador)')
s.m('u','f','Capturar proveedor y productos'); s.m('f','c','POST /compras/ordenes'); s.ref('c','d',REF)
s.m('c','d','Validar proveedor activo y requisición pendiente'); s.m('c','d','INSERT orden_compra (emitida) con folio OC')
s.open('loop','cada producto','c','d',40,40); s.m('c','d','INSERT detalle_oc; si el precio cambió, INSERT historial_precio'); s.close()
s.m('c','d','UPDATE requisicion a ordenada (si la orden viene de una)'); s.m('c','d','COMMIT'); s.m('c','f','201 Orden emitida','ret'); s.m('f','u','Mostrar orden','ret')
s.sec('3. Aprobar la orden (rol gerente)')
s.m('u','f','Aprobar'); s.m('f','c','POST /compras/ordenes/{id}/aprobar'); s.ref('c','d',REF); s.m('c','d','Bloquear y leer la orden')
s.open('alt','estado emitida','f','d',60,40); s.m('c','d','UPDATE orden_compra a aprobada; COMMIT'); s.m('c','f','200 Orden aprobada','ret',keep=True); s.els('otro estado'); s.m('c','f','409 No puede pasar a aprobada','ret'); s.close(); s.m('f','u','Mostrar resultado','ret')
s.save(['Ventas también publica stock.cambiado al apartar o liberar existencias. Las requisiciones se pueden crear a mano.',ONE])

# 2 ------------------------------------------------
X=dict(u=45,f=145,c=290,i=425,e=545,k=670,d=775)
s=Seq('D-Secuencia-2-Compra-Recepcion','Secuencia: Compra (2 de 2) - Recepción y Cuenta por Pagar',[('u','actor','Usuario','',45),('f','ui','Frontend','React',145),('c','mod','Compras','router + service\n+ suscriptores',285),('i','mod','Inventario','service',415),('e','ev','events (C-05)','bus de eventos',530),('k','mod','Contabilidad','suscriptores\n+ service',652),('d','db','Base de datos','PostgreSQL',765)])
s.sec('1. Registrar la recepción (rol almacenista o comprador)')
s.m('u','f','Capturar lo recibido'); s.m('f','c','POST /compras/ordenes/{id}/recepciones'); s.ref('c','d',REF)
s.m('c','d','Bloquear la orden; validar que esté aprobada o parcial y las cantidades pendientes'); s.m('c','d','INSERT recepcion')
s.open('loop','cada línea recibida','c','d',52,46); s.m('c','d','INSERT detalle_recepcion')
s.open('alt','mercancía dañada','c','d',44,38); s.m('c','d','INSERT devolucion_compra (no entra al inventario)')
s.els('mercancía aceptada'); s.m('c','i','registrar_movimiento (entrada)'); s.m('i','d','INSERT movimiento; el trigger suma el stock'); s.m('i','e','publicar stock.cambiado'); s.m('e','c','al_cambiar_stock()'); s.m('c','d','Revisar punto de reorden; cerrar la alerta si se recuperó'); s.end('i','e'); s.close(); s.close()
s.m('c','d','UPDATE orden_compra a parcial o recibida')
s.sec('2. Contabilizar (automático, por evento)')
s.m('c','e','publicar recepcion.registrada (monto aceptado)'); s.m('e','k','al_recibir_mercancia()')
s.open('opt','monto mayor que 0','k','d',60,46); s.m('k','k','asiento_compra()'); s.m('k','d','INSERT asiento y líneas'); s.m('k','d','INSERT cuenta_pagar'); s.close(); s.end('k','e')
s.m('c','d','COMMIT (la base comprueba que debe = haber)'); s.m('c','f','201 Recepción registrada','ret'); s.m('f','u','Mostrar orden','ret')
s.save(['Póliza: cargo a Inventario e IVA acreditable, abono a Proveedores. El vencimiento depende de las condiciones de pago del proveedor.',ONE])

# 3 ------------------------------------------------
s=Seq('D-Secuencia-3-Venta-Orden','Secuencia: Venta (1 de 3) - Orden de Venta',[('u','actor','Usuario','',45),('f','ui','Frontend','React',175),('v','mod','Ventas','router + service',355),('e','ev','events (C-05)','bus de eventos',515),('c','mod','Compras','suscriptores',635),('d','db','Base de datos','PostgreSQL',760)])
s.sec('Crear la orden (rol vendedor)')
s.m('u','f','Capturar cliente y productos'); s.m('f','v','POST /ventas/ordenes'); s.ref('v','d',REF)
s.m('v','d','Bloquear al cliente y leer los productos'); s.m('v','d','credito_cliente(): límite de crédito y adeudo total'); s.m('d','v','límite y adeudo','ret'); s.selfw=330; s.m('v','v','supera_credito(): adeudo + esta venta contra el límite')
s.open('alt','excede el límite de crédito','f','d',60,46); s.m('v','f','409 Límite de crédito excedido','ret',keep=True)
s.els('crédito suficiente'); s.m('v','d','INSERT orden_venta (confirmada) con folio OV y comisión')
s.open('loop','cada producto','f','d',53,40)
s.m('v','d','Apartar existencia en el almacén con más disponible: UPDATE stock (reservado)')
s.open('alt','sin existencia suficiente','f','d',46,34); s.m('v','f','409 Stock insuficiente; se revierte todo','ret',keep=True)
s.els('existencia apartada'); s.m('v','d','INSERT detalle_ov (precio, descuento, costo y almacén)'); s.m('v','e','publicar stock.cambiado'); s.m('e','c','al_cambiar_stock()'); s.m('c','d','Si quedó bajo: INSERT requisicion y alerta'); s.end('c','e'); s.close(); s.close()
s.m('v','d','COMMIT'); s.m('v','f','201 Orden confirmada','ret'); s.close(); s.m('f','u','Mostrar resultado','ret')
s.save(['La orden también puede nacer de una cotización vigente: POST /ventas/cotizaciones/{id}/convertir usa este mismo proceso.',ONE])

# 4 ------------------------------------------------
s=Seq('D-Secuencia-4-Venta-Factura-Cobro','Secuencia: Venta (2 de 3) - Factura y Cobro',[('u','actor','Usuario','',45),('f','ui','Frontend','React',175),('v','mod','Ventas','router + service',355),('e','ev','events (C-05)','bus de eventos',505),('k','mod','Contabilidad','suscriptores\n+ service',635),('d','db','Base de datos','PostgreSQL',760)])
s.sec('1. Facturar (rol vendedor o contador)')
s.m('u','f','Facturar'); s.m('f','v','POST /ventas/ordenes/{id}/facturar'); s.ref('v','d',REF)
s.m('v','d','Bloquear la orden y leer sus líneas')
s.open('alt','orden confirmada','f','d',60,46); s.m('v','d','INSERT factura con folio FA (IVA 16 %)'); s.m('v','d','UPDATE orden_venta a facturada')
s.m('v','e','publicar venta.facturada'); s.m('e','k','al_facturar()'); s.m('k','d','INSERT asiento y líneas'); s.end('k','e')
s.m('v','d','COMMIT (la base comprueba que debe = haber)'); s.m('v','f','200 Factura generada','ret',keep=True)
s.els('otro estado'); s.m('v','f','409 No puede pasar a facturada','ret'); s.close(); s.m('f','u','Mostrar resultado','ret')
s.sec('2. Cobrar la factura (rol vendedor o contador)')
s.m('u','f','Registrar pago'); s.m('f','v','POST /ventas/facturas/{id}/pagos'); s.ref('v','d',REF); s.m('v','d','Bloquear la factura y leer su saldo'); s.m('d','v','folio y saldo','ret')
s.open('alt','el monto no excede el saldo','f','d',60,46); s.m('v','d','INSERT pago'); s.m('v','e','publicar pago.registrado'); s.m('e','k','al_cobrar()'); s.m('k','d','INSERT asiento y líneas'); s.end('k','e'); s.m('v','d','COMMIT (la base comprueba que debe = haber)'); s.m('v','f','201 Pago y saldo restante','ret',keep=True)
s.els('excede el saldo o ya está pagada'); s.m('v','f','409 Pago rechazado','ret'); s.close(); s.m('f','u','Mostrar resultado','ret')
s.save(['Póliza de venta: cargo a Clientes, abono a Ventas e IVA trasladado. Póliza de cobro: cargo a Bancos, abono a Clientes.','El cobro puede hacerse antes o después del envío, en uno o varios pagos.',ONE])

# 5 ------------------------------------------------
s=Seq('D-Secuencia-5-Venta-Envio','Secuencia: Venta (3 de 3) - Envío y Entrega',[('u','actor','Usuario','',45),('f','ui','Frontend','React',145),('v','mod','Ventas','router + service',295),('i','mod','Inventario','service',425),('e','ev','events (C-05)','bus de eventos',535),('k','mod','Contabilidad','suscriptores\n+ service',655),('d','db','Base de datos','PostgreSQL',765)])
s.ref('f','d','Cada petición verifica antes la sesión y el rol (D-Secuencia-0)')
s.sec('1. Preparar el envío (rol almacenista o vendedor)')
s.m('u','f','Preparar envío'); s.m('f','v','POST /ventas/ordenes/{id}/envio'); s.m('v','d','Validar que la orden esté facturada y sin envío'); s.m('v','d','INSERT envio (preparado) con remisión RM; COMMIT'); s.m('v','f','201 Envío preparado','ret'); s.end('f')
s.sec('2. Despachar (rol almacenista)')
s.m('u','f','Despachar'); s.m('f','v','POST /ventas/envios/{id}/despachar'); s.m('v','d','Validar envío preparado y orden facturada')
s.open('loop','cada producto','v','d',44,42); s.m('v','d','Liberar la reserva: UPDATE stock (reservado)'); s.m('v','i','registrar_movimiento (salida)'); s.m('i','d','INSERT movimiento; el trigger resta el stock'); s.end('i'); s.close()
s.m('v','d','UPDATE envio a en_camino y orden_venta a enviada'); s.m('v','e','publicar venta.despachada (costo)'); s.m('e','k','al_despachar()'); s.m('k','d','INSERT asiento y líneas'); s.end('k','e'); s.m('v','d','COMMIT (la base comprueba que debe = haber)'); s.m('v','f','200 Envío en camino','ret'); s.end('f')
s.sec('3. Confirmar la entrega (rol almacenista o vendedor)')
s.m('u','f','Entregar'); s.m('f','v','POST /ventas/envios/{id}/entregar'); s.m('v','d','Validar que el envío esté en camino'); s.m('v','d','UPDATE envio a entregado y orden_venta a entregada; COMMIT'); s.m('v','f','200 Envío entregado','ret'); s.m('f','u','Mostrar envío','ret')
s.save(['Póliza de despacho: cargo a Costo de ventas, abono a Inventario.','Al liberar y mover stock también se publica stock.cambiado; Compras reacciona como en D-Secuencia-1.','Si el estado no corresponde, la API responde 409 y no guarda nada.'])

# 6 ------------------------------------------------
s=Seq('D-Secuencia-6-Nomina','Secuencia: Nómina y su Póliza Contable',[('u','actor','Usuario','',45),('f','ui','Frontend','React',165),('r','mod','RRHH','router + service',345),('e','ev','events (C-05)','bus de eventos',495),('k','mod','Contabilidad','suscriptores\n+ service',630),('d','db','Base de datos','PostgreSQL',760)])
s.sec('1. Vista previa (rol RRHH, gerente o contador)')
s.m('u','f','Elegir el mes'); s.m('f','r','GET /rrhh/nomina-calculo ?periodo=AAAA-MM'); s.ref('r','d',REF)
s.m('r','d','Leer empleados activos, faltas del mes y comisiones de ventas'); s.m('d','r','salario, faltas, comisiones','ret')
s.open('loop','cada empleado','r','d',50,42); s.selfw=372; s.m('r','r','calcular_nomina(): sueldo - faltas + comisiones - retenciones'); s.close()
s.m('r','f','200 Cálculo (sin guardar)','ret'); s.m('f','u','Mostrar vista previa','ret')
s.sec('2. Generar la nómina (rol RRHH)')
s.m('u','f','Confirmar'); s.m('f','r','POST /rrhh/nomina'); s.ref('r','d',REF)
s.m('r','d','Bloquear el periodo (una sola generación a la vez)'); s.m('r','r','Recalcular y descartar a los empleados que ya tienen nómina del mes')
s.open('alt','no hay nóminas nuevas','f','d',60,50); s.m('r','f','409 La nómina ya está generada','ret',keep=True)
s.els('hay nóminas nuevas'); s.open('loop','cada empleado nuevo','r','d',50,42); s.m('r','d','INSERT nomina'); s.close()
s.m('r','e','publicar nomina.generada'); s.m('e','k','al_generar_nomina()'); s.m('k','k','asiento_nomina()') if False else None
s.m('k','d','INSERT asiento y líneas'); s.m('k','d','UPDATE nomina (asiento_id)'); s.end('k','e')
s.m('r','d','COMMIT (la base comprueba que debe = haber)'); s.m('r','f','201 Nómina generada','ret'); s.close(); s.m('f','u','Mostrar resultado','ret')
s.save(['Póliza: cargo a Sueldos, abono a Retenciones y Bancos. Un mes futuro se rechaza con 422.',ONE])

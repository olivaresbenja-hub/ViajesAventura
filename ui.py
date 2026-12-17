import sqlite3
import tkinter as tk
from tkinter import ttk
from tkinter.font import Font
from datetime import datetime, date, timedelta
from pathlib import Path
from cuaderno import TEMAS, DIAS, tema_local, mes, fechas, rango, semana, ocupacion, plazas

try:
    import customtkinter as ctk
except ImportError:
    ctk = None


def pesos(n):
    return f"${n:,}".replace(",", ".")


def ventana():
    return ctk.CTk() if ctk else tk.Tk()


from vista_agente import VistaAgente

class Aplicacion(VistaAgente):
    def __init__(self, root, s):
        self.root, self.s = root, s
        root.title("Viajes Aventura")
        root.geometry("1080x730")
        root.minsize(960, 560)
        self.rol = None
        self.modo = "Auto"
        self.imagenes = {p.stem: tk.PhotoImage(master=root, file=str(p))
                         for p in Path(__file__).with_name("recursos").glob("*.png")}
        self.estilo = ttk.Style(root)
        self.estilo.theme_use("clam")
        self.base = tk.Frame(root)
        self.base.pack(fill="both", expand=True)
        self.tema = None
        self.reloj()
        self.login()

    def reloj(self):
        if self.modo == "Auto":
            self.aplicar(tema_local(datetime.now().hour))
        self.root.after(30000, self.reloj)

    def aplicar(self, tema):
        if tema == self.tema:
            return
        self.tema = tema
        self.pal = TEMAS[tema]
        self.root.iconphoto(True, self.imagenes["Simbolo-A-icono-"+tema])
        self.estilo.configure("TCheckbutton", background=self.pal["papel"], foreground=self.pal["tinta"])
        self.estilo.map("TCheckbutton", background=[("active", self.pal["elegido"])])
        self.estilo.configure("TCombobox",padding=9,arrowsize=14,arrowcolor=self.pal["tinta"],
                              background=self.pal["barra"],bordercolor=self.pal["linea"])
        self.estilo.map("TCombobox",fieldbackground=[("readonly",self.pal["barra"])],
                        foreground=[("readonly",self.pal["tinta"])],
                        selectbackground=[("readonly",self.pal["barra"])],
                        selectforeground=[("readonly",self.pal["tinta"])])
        def pintar(w):
            self.pintar(w)
            for hijo in w.winfo_children():
                pintar(hijo)
        pintar(self.base)

    def pintar(self, w):
        if hasattr(w, "variante"):
            self.pintar_boton(w)
            return
        if hasattr(w, "colores"):
            w.configure(**{k:self.pal[v] for k,v in w.colores.items()})
        if hasattr(w, "arte"):
            w.configure(image=self.imagenes[w.arte+"-"+self.tema])

    def color(self, w, **kw):
        w.colores = kw
        self.pintar(w)
        return w

    def marco(self, p, fondo=None, **kw):
        return self.color(tk.Frame(p, **kw), bg=fondo or p.colores["bg"])

    def rotulo(self, p, t="", tam=15, tono="tinta", fondo=None, fuente="Segoe UI", **kw):
        w = tk.Label(p, text=t, font=(fuente,-tam), bd=0, padx=0, pady=0, **kw)
        return self.color(w, bg=fondo or p.colores["bg"], fg=tono)

    def arte(self, p, nombre):
        w = self.rotulo(p)
        w.arte = nombre
        self.pintar(w)
        return w

    def pintar_boton(self, w):
        exterior = self.pal[w.master.colores["bg"]]
        fondo, tinta, linea = exterior, self.pal["tinta"], None
        if w.variante == "principal":
            fondo, tinta = self.pal["boton"], self.pal["sobre"]
            if w.hover:
                fondo = "#286859" if self.tema == "Dia" else "#def5cc"
        elif w.variante == "retirar":
            tinta, realce = (("#9d3b20","#f6e2d5") if self.tema=="Dia" else ("#ffb49a","#483436"))
            if w.hover:
                fondo = realce
        else:
            if w.variante in ("editar","flecha","tema"):
                linea = self.pal["linea"]
            if w.variante == "enlace":
                tinta = self.pal["acento"]
            if w.hover:
                fondo = self.pal["elegido"]
        if w.focus_get() == w:
            linea = self.pal["tinta"]
        ancho, alto = w.fondo.width(), w.fondo.height()
        def superficie(color, margen):
            for i, recorte in enumerate((5,3,2,1,1,0)):
                x = margen + recorte
                y = margen + i
                w.fondo.put(color, to=(x,y,ancho-x,alto-y))
        if linea:
            superficie(linea,0)
        superficie(fondo,1 if linea else 0)
        w.configure(bg=exterior,activebackground=exterior,fg=tinta,activeforeground=tinta)

    def accion(self, p, t, fn, variante="nav"):
        tam = 21 if variante=="flecha" else 15
        w = tk.Button(p,text=t,font=("Segoe UI Semibold",-tam),bd=0,relief="flat",
                      cursor="hand2",command=lambda:self.ejecutar(fn),
                      compound="center",padx=0,pady=0,takefocus=True)
        w.variante, w.hover = variante, False
        principal = variante == "principal"
        ancho = Font(root=self.root,font=w["font"]).measure(t) + (40 if principal else 24)
        ancho = {"tema":100,"flecha":36}.get(variante,ancho)
        w.fondo = tk.PhotoImage(master=w,width=ancho,height=42 if principal else 36)
        w.configure(image=w.fondo)
        def resaltar(event):
            if event.type in (tk.EventType.Enter,tk.EventType.Leave):
                w.hover = event.type == tk.EventType.Enter
            self.pintar_boton(w)
        for evento in ("<Enter>","<Leave>","<FocusIn>","<FocusOut>"):
            w.bind(evento,resaltar)
        w.bind("<Return>",lambda event:w.invoke())
        self.pintar_boton(w)
        return w

    def boton(self, p, texto, fn, lado="left", variante="principal"):
        w = self.accion(p,texto,fn,variante)
        w.pack(side=lado, padx=5, pady=6)
        return w

    def texto(self, p, t, tam=11, color="tinta", serif=False, lado="top"):
        self.rotulo(p,t,round(tam*1.36),color,fuente="Georgia" if serif else "Segoe UI",
                    justify="left",wraplength=720).pack(side=lado,anchor="w",padx=6,pady=2)

    def fila(self, p):
        f = self.marco(p)
        f.pack(fill="x")
        return f

    def campo(self, p, valor="", oculta=False):
        w = tk.Entry(p, font=("Segoe UI",-16), show="•" if oculta else "", bd=0,
                     highlightthickness=1, width=14)
        self.color(w, bg=p.colores["bg"], fg="tinta", insertbackground="tinta",
                   highlightbackground="suave", highlightcolor="acento")
        w.insert(0,valor)
        return w

    def entrada(self,p,etiqueta,valor="",oculta=False):
        self.texto(p,etiqueta,10,"suave")
        w = self.campo(p,valor,oculta)
        w.pack(fill="x",padx=6,pady=(0,6),ipady=5)
        return w

    def cambiar(self):
        self.modo = {"Auto":"Dia","Dia":"Noche","Noche":"Auto"}[self.modo]
        self.aplicar(tema_local(datetime.now().hour) if self.modo=="Auto" else self.modo)
        self.selector.configure(text=self.etiqueta_tema())

    def etiqueta_tema(self):
        return {"Auto":"◐  Auto","Dia":"☀  Día","Noche":"☾  Noche"}[self.modo]

    def pagina(self, titulo="", activa="", alta=None):
        for w in self.base.winfo_children():
            w.destroy()
        self.color(self.base,bg="papel")
        barra = self.marco(self.base,"barra",padx=28,height=82)
        barra.pack_propagate(False)
        if self.rol:
            barra.pack(fill="x")
            self.arte(barra,"Horizontal").pack(side="left")
            self.accion(barra,"Salir",self.login,"enlace").pack(side="right")
            self.rotulo(barra,"Admin" if self.rol=="administrador" else "Agente" if self.rol=="agente" else "Cliente",14,"suave").pack(side="right",padx=6)
        if self.rol:
            self.selector = self.accion(barra,self.etiqueta_tema(),self.cambiar,"tema")
            self.selector.pack(side="right",padx=12)
            menu = ([("Reservas",self.resumen),("Paquetes",self.paquetes),("Destinos",self.destinos)]
                    if self.rol=="administrador" else [("Explorar",self.catalogo),("Mis reservas",self.historial)])
            if self.rol=="agente":
                menu=[("Nueva reserva",self.venta),("Mis ventas",self.ventas),("Clientes",self.clientes)]
            for t,fn in reversed(menu):
                caja = self.marco(barra)
                caja.pack(side="right",padx=2)
                self.accion(caja,t,fn).pack()
                self.marco(caja,"acento" if activa==t else "barra",height=3).pack(fill="x")
        c = self.color(tk.Canvas(self.base,highlightthickness=0),bg="papel")
        scroll = ttk.Scrollbar(self.base,command=c.yview)
        c.pack(fill="both",expand=True)
        self.body = self.marco(c,padx=36 if titulo else 0,pady=24 if titulo else 0)
        item = c.create_window(0,0,window=self.body,anchor="nw")
        def ajustar(e=None):
            c.itemconfigure(item,width=c.winfo_width(),height=max(c.winfo_height(),self.body.winfo_reqheight()))
            c.configure(scrollregion=c.bbox("all"))
            if self.body.winfo_reqheight()>c.winfo_height():
                scroll.place(relx=1,y=0,anchor="ne",relheight=1)
            else:
                scroll.place_forget()
        c.bind("<Configure>",ajustar)
        self.body.bind("<Configure>",ajustar)
        self.ajustar = ajustar
        c.configure(yscrollcommand=scroll.set)
        self.root.bind("<MouseWheel>",lambda e:c.yview_scroll(-int(e.delta/120),"units"))
        if titulo:
            cabecera=self.fila(self.body)
            self.cabecera=cabecera
            self.texto(cabecera,titulo,23,serif=True,lado="left")
            if alta:
                self.boton(cabecera,"＋  "+alta[0],alta[1],"right")
                self.marco(self.body,"linea",height=1).pack(fill="x",pady=(14,0))

    def tarjeta(self,titulo):
        p=self.marco(self.body,"barra",padx=18,pady=12)
        p.pack(fill="x",pady=8)
        self.texto(p,titulo,16,serif=True)
        return p

    def login(self,registro=False):
        self.s.salir()
        self.titular=None
        self.rol=None
        self.filtro=""
        self.seleccion=None
        self.pagina()
        self.body.columnconfigure((0,1),weight=1,uniform="mitad")
        self.body.rowconfigure(0,weight=1,minsize=550)
        portada=self.marco(self.body,"lado")
        portada.grid(row=0,column=0,sticky="nsew")
        self.arte(portada,"TapaLlanquihue" if registro else "TapaElqui").place(
            relx=.5,rely=1,anchor="s",relwidth=1,relheight=.59)
        self.arte(portada,"Portada").place(relx=.5,rely=.205,anchor="center")
        zona=self.marco(self.body,padx=12,pady=65)
        zona.grid(row=0,column=1,sticky="nsew")
        self.selector=self.accion(zona,self.etiqueta_tema(),self.cambiar,"tema")
        self.selector.place(relx=1,x=-14,y=20,anchor="ne")
        p=self.marco(zona)
        p.pack(expand=True)
        self.marco(p,width=366,height=1).pack()
        self.rotulo(p,"Crear cuenta" if registro else "Iniciar sesión",37,fuente="Georgia").pack(
            anchor="w",padx=6,pady=(0,16 if registro else 26))
        if registro:
            nombre=self.entrada(p,"Nombre")
        correo=self.entrada(p,"Correo electrónico")
        clave=self.entrada(p,"Contraseña · mínimo 12 caracteres" if registro else "Contraseña",oculta=True)
        campos=[clave]
        if registro:
            campos.append(self.entrada(p,"Repite tu contraseña",oculta=True))
        def mostrar():
            for campo in campos:
                campo.configure(show="" if campo.cget("show") else "•")
        for w in p.winfo_children():
            if isinstance(w,tk.Entry):
                w.pack_configure(ipady=8 if registro else 12,pady=(3,10 if registro else 18))
        ttk.Checkbutton(p,text="Mostrar contraseña",command=mostrar).pack(anchor="w",padx=6,pady=(4,14))
        (nombre if registro else correo).focus_set()
        def aceptar():
            if registro:
                if clave.get()!=campos[-1].get():
                    raise ValueError("Las contraseñas no coinciden.")
                self.s.registrar(nombre.get(),correo.get(),clave.get())
            self.rol=self.s.entrar(correo.get(),clave.get())
            {"administrador":self.resumen, "agente":self.clientes, "cliente":self.catalogo}[self.rol]()
        f=self.fila(p)
        self.boton(f,"Registrarme" if registro else "Entrar",aceptar)
        self.boton(f,"Volver" if registro else "Crear cuenta",lambda:self.login(not registro),variante="editar")
        campos[-1].bind("<Return>",lambda e:self.ejecutar(aceptar))

    def catalogo(self):
        viajes = self.s.catalogo(self.filtro)
        self.pagina(activa="Explorar")
        self.body.columnconfigure(0, minsize=350)
        self.body.columnconfigure(1, minsize=730)
        self.body.grid_anchor("n")
        def ancho(event):
            izquierda=min(350, max(290, event.width-730))
            self.body.columnconfigure(0, minsize=izquierda)
            self.body.columnconfigure(1, minsize=max(1,min(730,event.width-izquierda)),weight=1 if event.width<1080 else 0)
        self.body.bind("<Configure>",ancho,add="+")
        self.body.rowconfigure(0, weight=1)
        lado=self.marco(self.body,"lado",padx=22,pady=30)
        lado.grid(row=0,column=0,sticky="nsew")
        self.rotulo(lado,"Viajes por Chile",29,fuente="Segoe UI Semibold").pack(anchor="w",padx=6,pady=(0,14))
        f=self.fila(lado)
        e=self.campo(f,self.filtro)
        e.pack(side="left",fill="x",expand=True,ipady=7,padx=5)
        def buscar():
            self.filtro=e.get()
            self.catalogo()
        e.bind("<Return>",lambda ev:self.ejecutar(buscar))
        self.accion(f,"Buscar",buscar,"editar").pack(side="right")
        self.rotulo(lado,"Por viaje o destino",13,"suave").pack(anchor="w",padx=6,pady=(2,12))
        if not viajes:
            self.texto(lado,"Sin resultados.")
            return
        actual=next((v for v in viajes if v["id"]==self.seleccion),viajes[0])
        self.seleccion=actual["id"]
        for v in viajes:
            elegido=v is actual
            exterior=self.marco(lado,"acento" if elegido else "lado")
            exterior.pack(fill="x",pady=2)
            p=self.marco(exterior,"elegido" if elegido else "lado",padx=16,pady=15)
            p.pack(fill="x",padx=(3,0))
            self.rotulo(p,rango(*fechas(v)),14,"suave").pack(anchor="w")
            self.rotulo(p,v["nombre"],20,fuente="Segoe UI Semibold",wraplength=254,justify="left").pack(anchor="w",pady=5)
            f=self.fila(p)
            self.rotulo(f,plazas(v["libres"])).pack(side="left")
            self.rotulo(f,pesos(v["precio_clp"]),17,fuente="Segoe UI Semibold").pack(side="right")
            def elegir(event,uid=v["id"]):
                self.seleccion=uid
                self.ejecutar(self.catalogo)
            p.configure(takefocus=True,highlightthickness=1)
            self.color(p,bg=p.colores["bg"],highlightbackground=p.colores["bg"],highlightcolor="acento")
            p.bind("<Return>",elegir)
            for w in [p,*p.winfo_children(),*f.winfo_children()]:
                w.configure(cursor="hand2")
                w.bind("<Button-1>",elegir)
        detalle=self.marco(self.body)
        detalle.grid(row=0,column=1,sticky="new")
        self.itinerario(detalle,actual)

    def itinerario(self,p,v):
        paisajes={"Valle del Elqui":"Elqui","Lago Llanquihue":"Llanquihue"}
        if v["nombre"] in paisajes:
            banner=self.marco(p,height=236,width=1)
            banner.pack(fill="x")
            banner.pack_propagate(False)
            self.arte(banner,paisajes[v["nombre"]]).pack(fill="both",expand=True)
        cuerpo=self.marco(p,padx=38,pady=18)
        cuerpo.pack(fill="x")
        f=self.fila(cuerpo)
        self.rotulo(f,v["nombre"],39,fuente="Georgia",justify="left",wraplength=390).pack(side="left")
        cupo=self.marco(f)
        cupo.pack(side="right")
        self.rotulo(cupo,plazas(v["libres"]),16,"acento",fuente="Segoe UI Semibold").pack(anchor="e")
        self.rotulo(cupo,f"de {v['capacidad']} en total",14,"suave").pack(anchor="e")
        self.rotulo(cuerpo," → ".join(d["nombre"] for d in v["tramos"]),18,"suave",wraplength=520,justify="left").pack(anchor="w",pady=(4,17))
        a,b=fechas(v)
        noches=(b-a).days
        f=self.fila(cuerpo)
        encabezado=mes(a).capitalize() if a.month==b.month and a.year==b.year else rango(a,b)
        self.rotulo(f,encabezado,17,fuente="Segoe UI Semibold").pack(side="left")
        duracion=f"{noches+1} días · {noches} noches" if noches>1 else ("2 días · 1 noche" if noches else "1 día")
        self.rotulo(f,duracion,15,"suave").pack(side="right")
        calendario=self.fila(cuerpo)
        for i,d in enumerate(semana(a,b)):
            calendario.columnconfigure(i,weight=1,uniform="semana")
            borde=d in (a,b)
            fondo="extremo" if borde else "tramo" if d is None or a<d<b else "papel"
            self.rotulo(calendario,DIAS[d.weekday()] if d else "",14,"suave").grid(row=0,column=i,pady=(12,5))
            self.rotulo(calendario,d.day if d else "…",18,"sobre" if borde else "tinta",fondo).grid(row=1,column=i,sticky="ew",ipady=7)
            if borde:
                texto="Ida y vuelta" if a==b else "Salida" if d==a else "Regreso"
                self.rotulo(calendario,texto,13,"acento").grid(row=2,column=i,pady=5)
        self.marco(cuerpo,"linea",height=1).pack(fill="x",pady=14)
        f=self.fila(cuerpo)
        self.rotulo(f,pesos(v["precio_clp"]),24,fuente="Segoe UI Semibold").pack(side="left")
        self.rotulo(f,"por persona",15,"suave").pack(side="left",padx=12)
        if v["libres"]:
            self.boton(f,"Reservar   →",lambda:self.reservar(v),"right")

    def linea(self,p,espacio=14):
        self.marco(p,"linea",height=1).pack(fill="x",pady=espacio)

    def informacion_reserva(self,r):
        estado={"cancelada":"Cancelada","agencia":"Cancelada por la agencia",
                "confirmada":"Confirmada"}[r["estado"]]
        cantidad="1 plaza" if r["plazas"]==1 else f"{r['plazas']} plazas"
        return estado,cantidad

    def paisaje_reserva(self,p,r,alto,ancho=None):
        paisaje={"Valle del Elqui":"Elqui","Lago Llanquihue":"Llanquihue"}.get(r["nombre"])
        if not paisaje and not ancho:
            return
        marco=self.marco(p,"lado",height=alto,width=ancho or 1)
        if ancho:
            marco.pack(side="left",fill="y")
        else:
            marco.pack(fill="x")
        marco.pack_propagate(False)
        imagen=self.arte(marco,paisaje or "Compartida")
        if not ancho:
            imagen.configure(anchor="n")
        imagen.pack(fill="both",expand=True)

    def historial(self):
        filas=self.s.historial()
        self.pagina("Mis reservas","Mis reservas")
        if not filas:
            self.texto(self.body,"Aún no tienes reservas.",13,"suave")
            self.boton(self.fila(self.body),"Explorar viajes",self.catalogo)
            return
        vigentes=[r for r in filas if r["estado"]=="confirmada"]
        n=len(vigentes)
        m=len(filas)-n
        resumen=("1 confirmada" if n==1 else f"{n} confirmadas")+"   ·   "+(
            "1 cancelada" if m==1 else f"{m} canceladas")
        self.rotulo(self.cabecera,resumen,15,"suave").pack(side="right",padx=6)
        hoy=date.today()
        proxima=min((r for r in vigentes if fechas(r)[0]>=hoy),key=fechas,default=None)
        if proxima:
            self.billete(proxima)
        otras=[r for r in filas if r is not proxima]
        if otras:
            self.texto(self.body,"Otras reservas" if proxima else "Historial",17,serif=True)
        for r in otras:
            self.linea(self.body,6)
            fila=self.fila(self.body)
            estado,cantidad=self.informacion_reserva(r)
            self.boton(fila,"Ver detalle",lambda x=r:self.detalle_cliente(x["id"]),"right","editar")
            self.rotulo(fila,pesos(r["total_clp"]),16).pack(side="right",padx=18)
            self.rotulo(fila,f"Nº {r['id']:03}\n{rango(*fechas(r))}",15,wraplength=166).pack(side="left",padx=(6,24))
            self.rotulo(fila,r["nombre"],17,fuente="Segoe UI Semibold",wraplength=230,
                        justify="left").pack(side="left")
            info=cantidad if r["estado"]=="confirmada" else estado
            self.rotulo(fila,info,15,"suave",wraplength=134).pack(side="right",padx=14)

    def billete(self,r):
        p=self.marco(self.body,"barra")
        p.pack(fill="x",pady=(24,30))
        self.paisaje_reserva(p,r,229,280)
        derecha=self.marco(p,padx=16,pady=23)
        derecha.pack(side="right",fill="y")
        self.marco(p,"linea",width=1).pack(side="right",fill="y")
        self.rotulo(derecha,self.informacion_reserva(r)[1],15,"suave").pack(anchor="e",padx=6)
        self.rotulo(derecha,pesos(r["total_clp"]),26,fuente="Segoe UI Semibold").pack(anchor="e",padx=6,pady=(2,14))
        self.accion(derecha,"Ver detalle",lambda:self.detalle_cliente(r["id"]),"editar").pack(anchor="e",padx=6)
        a,b=fechas(r)
        if a>date.today():
            self.rotulo(derecha,f"Hasta el {a-timedelta(days=1):%d/%m/%Y}",13,"suave").pack(anchor="e")
            self.accion(derecha,"Cancelar reserva",lambda:self.cancelar(r["id"],False),"retirar").pack(anchor="e",pady=5)
        centro=self.marco(p,padx=23,pady=26)
        centro.pack(fill="both",expand=True)
        self.rotulo(centro,f"PRÓXIMA SALIDA    /    Nº {r['id']:03}",14,"acento",fuente="Segoe UI Semibold").pack(anchor="w")
        self.rotulo(centro,r["nombre"],30,fuente="Georgia",wraplength=340,justify="left").pack(anchor="w",pady=11)
        self.rotulo(centro,"  →  ".join(d["destino"] for d in r["detalle"]),17,
                    wraplength=340,justify="left").pack(anchor="w")
        self.linea(centro,19)
        fila=self.fila(centro)
        dias=(b-a).days+1
        self.rotulo(fila,rango(a,b),16,fuente="Segoe UI Semibold").pack(side="left")
        duracion="1 día" if dias==1 else "2 días · 1 noche" if dias==2 else f"{dias} días · {dias-1} noches"
        self.rotulo(fila,duracion,14,"suave").pack(side="right")

    def detalle_cliente(self,uid):
        filas=self.s.historial()
        r=next((x for x in filas if x["id"]==uid),None)
        if not r:
            return self.historial()
        self.pagina(activa="Mis reservas")
        lado=self.marco(self.body,"lado",padx=18,pady=22)
        lado.pack(side="left",fill="y")
        self.marco(lado,width=282,height=1).pack()
        self.boton(self.fila(lado),"←  Mis reservas",self.historial,variante="enlace")
        for x in filas:
            estado,cantidad=self.informacion_reserva(x)
            t=f"{rango(*fechas(x))}   ·   Nº {x['id']:03}\n{x['nombre']}\n{estado}   ·   {pesos(x['total_clp'])}"
            boton=tk.Button(lado,text=t,font=("Segoe UI",-15),anchor="w",justify="left",wraplength=252,
                            relief="flat",bd=0,padx=12,pady=13,cursor="hand2",
                            command=lambda i=x["id"]:self.ejecutar(lambda:self.detalle_cliente(i)))
            self.color(boton,bg="elegido" if x["id"]==uid else "lado",fg="tinta",
                       activebackground="elegido",activeforeground="tinta")
            boton.pack(fill="x",pady=4)
            boton.bind("<Return>",lambda e:e.widget.invoke())
        derecha=self.marco(self.body)
        derecha.pack(fill="both",expand=True)
        self.paisaje_reserva(derecha,r,190)
        p=self.marco(derecha,padx=34,pady=22)
        p.pack(fill="x")
        estado,cantidad=self.informacion_reserva(r)
        f=self.fila(p)
        self.rotulo(f,f"RESERVA Nº {uid:03}",15,"acento").pack(side="left")
        self.rotulo(f,estado,16,"acento",fuente="Segoe UI Semibold").pack(side="right")
        self.rotulo(p,r["nombre"],35,fuente="Georgia",wraplength=540,justify="left").pack(anchor="w",pady=10)
        self.rotulo(p,rango(*fechas(r))+"    ·    "+cantidad,17).pack(anchor="w")
        self.linea(p,18)
        self.rotulo(p,f"{pesos(r['precio_unitario_clp'])} por persona",15,"suave").pack(anchor="w")
        for d in r["detalle"]:
            f=self.fila(p)
            self.rotulo(f,pesos(r["plazas"]*d["tarifa"]),16,fuente="Segoe UI Semibold").pack(side="right",padx=(18,0))
            self.rotulo(f,d["destino"],16,wraplength=330,justify="left").pack(side="left",pady=6)
            self.rotulo(f,f"{r['plazas']} × {pesos(d['tarifa'])}",16).pack(side="right")
        self.linea(p,18)
        f=self.fila(p)
        self.rotulo(f,"Total de la reserva",17).pack(side="left")
        self.rotulo(f,pesos(r["total_clp"]),25,fuente="Segoe UI Semibold").pack(side="right")
        if r["estado"]!="confirmada":
            motivo=r["motivo"] or "Cancelada por el cliente"
            self.rotulo(p,f"{motivo} · {r['cancelada_utc']} UTC\nA devolver {pesos(r['devolucion_clp'])}",
                        15,"suave",wraplength=490,justify="left").pack(anchor="w",pady=14)
        elif fechas(r)[0]>date.today():
            limite=fechas(r)[0]-timedelta(days=1)
            self.rotulo(p,f"Puedes cancelar hasta el {limite:%d/%m/%Y} inclusive.",15,"suave").pack(anchor="w",pady=6)
            self.boton(self.fila(p),"Cancelar reserva",lambda:self.cancelar(uid,False),"right","retirar")
        else:
            self.texto(p,"El plazo para cancelar ya terminó.",11,"suave")

    def resumen(self,base=None):
        filas,n,total=self.s.resumen()
        viajes=[v for v in self.s.paquetes() if v["estado"]=="publicado"]
        hoy=date.today()
        base=base or min((fechas(v)[0] for v in viajes if fechas(v)[0]>=hoy),default=hoy)
        base=date.fromordinal(max(1,min(base.toordinal(),date.max.toordinal()-13)))
        self.pagina(activa="Reservas")
        panel=self.marco(self.body,padx=38,pady=32)
        panel.pack(fill="x")
        f=self.fila(panel)
        fin=base+timedelta(13)
        periodo="Salidas de "+mes(base) if base.month==fin.month else rango(base,fin)
        self.rotulo(f,periodo,27,fuente="Segoe UI Semibold").pack(side="left")
        activas=sum(r["estado"]=="confirmada" for r in filas)
        for t,val in [("Importe reservado",pesos(total)),("Plazas reservadas",n),("Reservas activas",activas)]:
            caja=self.marco(f)
            caja.pack(side="right",padx=10)
            self.rotulo(caja,t,14,"suave").pack(anchor="w")
            self.rotulo(caja,val,20,fuente="Segoe UI Semibold").pack(anchor="w")
        agenda=self.marco(panel,"lado",padx=15,pady=14)
        agenda.pack(fill="x",pady=22)
        control=self.marco(agenda)
        control.grid(row=0,column=0,sticky="w")
        def mover(delta):
            self.resumen(date.fromordinal(max(1,min(date.max.toordinal()-13,base.toordinal()+delta))))
        self.accion(control,"‹",lambda:mover(-14),"flecha").pack(side="left")
        self.rotulo(control,"Ocupación",15,fuente="Segoe UI Semibold").pack(side="left",padx=10)
        self.accion(control,"›",lambda:mover(14),"flecha").pack(side="left")
        agenda.columnconfigure(0,minsize=220)
        for i in range(14):
            d=base+timedelta(i)
            agenda.columnconfigure(i+1,weight=1,uniform="dia")
            self.rotulo(agenda,f"{DIAS[d.weekday()][0]}\n{d.day}",15).grid(row=0,column=i+1)
        fila=0
        for v in sorted(viajes,key=fechas):
            a,b=fechas(v)
            sitio=ocupacion(a,b,base)
            if not sitio:
                continue
            fila+=1
            offset,largo=sitio
            caja=self.marco(agenda)
            caja.grid(row=fila,column=0,sticky="w",pady=9)
            self.rotulo(caja,v["nombre"],17,wraplength=205,justify="left").pack(anchor="w")
            self.rotulo(caja,f"{v['vendidas']} de {v['capacidad']} plazas reservadas",14,"suave").pack(anchor="w")
            etiqueta=rango(a,b)[:-5] if largo>=3 and a.month==b.month else f"{a.day}–{b.day}" if largo>=2 else "•"
            self.rotulo(agenda,etiqueta,14,"sobre","boton").grid(row=fila,column=offset+1,columnspan=largo,sticky="ew",ipady=7)
        if not fila:
            self.rotulo(agenda,"Sin viajes en estas fechas.",14,"suave").grid(row=1,column=0,pady=8)
        f=self.fila(panel)
        self.rotulo(f,"Reservas",23,fuente="Segoe UI Semibold").pack(side="left")
        e=self.campo(f)
        e.pack(side="right",ipady=4)
        self.rotulo(f,"Buscar viaje o destino",14,"suave").pack(side="right",padx=10)
        tabla=self.fila(panel)
        def mostrar(event=None):
            for w in tabla.winfo_children():
                w.destroy()
            filtro=e.get().strip().casefold()
            titulos=["N.º","Viaje","Titular","Plazas","Importe","Salida","Estado",""]
            for i,t in enumerate(titulos):
                tabla.columnconfigure(i,weight=1)
                self.rotulo(tabla,t,14,"suave").grid(row=0,column=i,sticky="w",pady=10)
            j=0
            for r in filas:
                if filtro not in " ".join([r["nombre"]]+[d["destino"] for d in r["detalle"]]).casefold():
                    continue
                j+=1
                self.marco(tabla,"linea",height=1).grid(row=j*2-1,column=0,columnspan=8,sticky="ew")
                valores=[f"{r['id']:03}",r["nombre"],r["titular"],r["plazas"],pesos(r["total_clp"]),r["inicio"],
                         "Cancelada por agencia" if r["estado"]=="agencia" else r["estado"].capitalize()]
                for i,t in enumerate(valores):
                    self.rotulo(tabla,t,15,wraplength=148,justify="left").grid(row=j*2,column=i,sticky="w",pady=14)
                self.accion(tabla,"Ver detalle",lambda x=r:self.detalle(x),"editar").grid(row=j*2,column=7,sticky="e")
            if not j:
                self.rotulo(tabla,"Sin reservas para mostrar.").grid(row=1,column=0,columnspan=8,sticky="w",pady=15)
        e.busqueda=tk.StringVar()
        e.configure(textvariable=e.busqueda)
        e.busqueda.trace_add("write",lambda *_: mostrar())
        mostrar()

    def detalle(self,r):
        self.pagina("Detalle de reserva","Reservas")
        self.listado([r],True)
        self.boton(self.fila(self.body),"←  Volver a reservas",self.resumen,variante="enlace")

    def dialogo(self,titulo,mensaje,aceptar="Entendido",volver=None,*,viaje=None,motivo=False):
        ventana=tk.Toplevel(self.base)
        ventana.withdraw()
        ventana.title("Viajes Aventura")
        ventana.transient(self.root)
        ventana.resizable(False,False)
        panel=self.marco(ventana,"barra",padx=28,pady=24)
        panel.pack(fill="both",expand=True)
        self.rotulo(panel,titulo,26,fuente="Georgia",wraplength=430,justify="left").pack(anchor="w")
        self.rotulo(panel,mensaje,16,"suave",wraplength=430,justify="left").pack(anchor="w",pady=(8,14))
        campo=None
        resultado=None
        if viaje:
            fila=self.fila(panel)
            self.rotulo(fila,"Plazas",16).pack(side="left")
            cantidad=tk.StringVar(master=ventana,value="1")
            campo=self.campo(fila)
            campo.configure(textvariable=cantidad,width=6,justify="center")
            def ajustar(delta):
                try:
                    valor=numero(cantidad)+delta
                except ValueError:
                    valor=1
                cantidad.set(str(max(1,min(viaje["libres"],valor))))
            self.accion(fila,"+",lambda:ajustar(1),"flecha").pack(side="right")
            campo.pack(side="right",ipady=6,padx=6)
            self.accion(fila,"−",lambda:ajustar(-1),"flecha").pack(side="right")
            total=self.rotulo(panel,tam=20,tono="acento",fuente="Segoe UI Semibold")
            total.pack(anchor="e",pady=(12,0))
            def actualizar(*args):
                try:
                    n=numero(cantidad)
                except ValueError:
                    n=0
                valido=1<=n<=viaje["libres"]
                total.configure(text="Total   "+pesos(n*viaje["precio_clp"]) if valido else "Revisa las plazas")
                confirmar.configure(state="normal" if valido else "disabled")
            cantidad.trace_add("write",actualizar)
        elif motivo:
            campo=self.entrada(panel,"Motivo de la agencia")
        self.marco(panel,"linea",height=1).pack(fill="x",pady=(18,10))
        acciones=self.fila(panel)
        def aceptar_datos():
            nonlocal resultado
            resultado=numero(cantidad) if viaje else campo.get() if motivo else True
            ventana.destroy()
        confirmar=self.boton(acciones,aceptar,aceptar_datos,"right","retirar" if volver and not viaje else "principal")
        inicial=confirmar
        if volver:
            inicial=self.boton(acciones,volver,ventana.destroy,variante="editar")
        if viaje:
            actualizar()
        ventana.bind("<Escape>",lambda e:ventana.destroy())
        ventana.update_idletasks()
        x=self.root.winfo_rootx()+(self.root.winfo_width()-ventana.winfo_reqwidth())//2
        y=self.root.winfo_rooty()+(self.root.winfo_height()-ventana.winfo_reqheight())//2
        ventana.geometry(f"+{x}+{y}")
        ventana.deiconify()
        ventana.grab_set()
        (campo or inicial).focus_set()
        ventana.wait_window()
        return resultado

    def ejecutar(self,fn):
        try:
            fn()
        except sqlite3.IntegrityError:
            self.dialogo("Revisa los datos","Comprueba los destinos, las fechas y las plazas ya vendidas.")
        except (ValueError,PermissionError) as e:
            self.dialogo("Revisa los datos",str(e))
        except sqlite3.Error:
            self.dialogo("Base de datos","No se pudo guardar. Revisa el archivo y vuelve a intentarlo.")

    def reservar(self,v):
        mensaje=f"{rango(*fechas(v))}  ·  {plazas(v['libres'])}\n{pesos(v['precio_clp'])} por persona"
        n=self.dialogo(v["nombre"],mensaje,"Confirmar reserva","Volver",viaje=v)
        if n:
            try:
                self.s.reservar(v["id"],n,v["precio_clp"],oferta=v)
            except ValueError:
                self.catalogo()
                raise
            self.historial()

    def listado(self,filas,admin=False):
        if not filas:
            self.texto(self.body,"Aún no hay reservas.")
        for r in filas:
            p=self.tarjeta(f"Reserva {r['id']}  ·  {r['nombre']}")
            estado="Cancelada por la agencia" if r["estado"]=="agencia" else r["estado"].capitalize()
            self.texto(p,f"{r['titular']}    ·    {r['inicio']} al {r['fin']}    ·    {estado}")
            self.texto(p,"   /   ".join(d["destino"]+" "+pesos(d["tarifa"]) for d in r["detalle"]),10,"suave")
            self.texto(p,f"{r['plazas']} plazas    ·    {pesos(r['total_clp'])}",13,"acento")
            if admin:
                self.texto(p, "Registrada por " + r["vendedor"], 11, "suave")
            if r["motivo"]:
                self.texto(p,f"{r['motivo']} · {r['cancelada_utc']} UTC · A devolver {pesos(r['devolucion_clp'])}")
            if r["estado"]=="confirmada":
                self.boton(self.fila(p),"Cancelar reserva",lambda rid=r["id"]:self.cancelar(rid,admin),variante="retirar")

    def cancelar(self,rid,admin):
        respuesta=self.dialogo(f"¿Cancelar la reserva {rid}?","Las plazas volverán a estar disponibles.",
                               "Cancelar reserva","Conservar reserva",motivo=admin)
        if respuesta is not None:
            self.s.cancelar(rid,respuesta if admin else None)
            self.resumen() if admin else self.historial()

    def registro(self, titulo, editar=None, retirar=None):
        fila = self.marco(self.body,pady=17)
        fila.pack(fill="x")
        if editar:
            acciones = self.marco(fila)
            acciones.pack(side="right")
            self.boton(acciones,"Editar",editar,variante="editar")
            if retirar:
                self.boton(acciones,"Retirar",retirar,variante="retirar")
        datos = self.marco(fila)
        datos.pack(side="left",fill="x",expand=True)
        self.rotulo(datos,titulo,23,fuente="Georgia",wraplength=610,justify="left").pack(anchor="w",padx=6)
        self.marco(self.body,"linea",height=1).pack(fill="x")
        return datos

    def destinos(self):
        self.pagina("Destinos de Chile","Destinos",("Nuevo destino",self.editar_destino))
        for d in self.s.destinos():
            retirar=(lambda x=d:self.baja(x["id"],False,x)) if d["activo"] else None
            p=self.registro(d["nombre"]+(" · Inactivo" if not d["activo"] else ""),
                            lambda x=d:self.editar_destino(x),retirar)
            self.texto(p,pesos(d["costo_clp"])+"   "+d["descripcion"],color="suave")

    def ficha(self,titulo,seccion):
        self.pagina(titulo,seccion)
        area=self.marco(self.body)
        area.pack(fill="x",pady=(24,6))
        for col in (0,1):
            area.columnconfigure(col,weight=1,uniform="ficha")
        datos=self.marco(area)
        datos.grid(row=0,column=0,sticky="new",padx=(0,20))
        lateral=self.marco(area,"lado",padx=26,pady=24)
        lateral.grid(row=0,column=1,sticky="nsew",padx=(20,0))
        return datos,lateral

    def pie_ficha(self,etiqueta,guardar,volver):
        self.linea(self.body,16)
        f=self.fila(self.body)
        self.boton(f,etiqueta,guardar,"right")
        self.boton(f,"Volver",volver,"right","editar")

    def dato(self,p,etiqueta,valor=""):
        self.rotulo(p,etiqueta,16,fuente="Segoe UI Semibold").pack(anchor="w",padx=6)
        w=self.campo(p,valor)
        w.pack(fill="x",padx=6,pady=(7,18),ipady=10)
        return w

    def refrescar_area(self):
        # El alto solicitado cambia al añadir una parada o escribir una descripción.
        self.body.after_idle(self.ajustar)

    def editar_destino(self,d=None):
        p,vista=self.ficha("Editar destino" if d else "Nuevo destino","Destinos")
        nombre=self.dato(p,"Nombre del destino",d["nombre"] if d else "")
        self.rotulo(p,"Descripción",16,fuente="Segoe UI Semibold").pack(anchor="w",padx=6)
        desc=tk.Text(p,height=4,width=1,font=("Segoe UI",-16),wrap="word",
                     padx=9,pady=9,bd=0,highlightthickness=1)
        self.color(desc,bg="barra",fg="tinta",highlightbackground="linea",
                   highlightcolor="acento",insertbackground="tinta")
        desc.pack(fill="x",padx=6,pady=(7,18))
        desc.insert("1.0",d["descripcion"] if d else "")
        desc.bind("<Tab>",lambda e:(e.widget.tk_focusNext().focus_set(),"break")[1])
        costo=self.dato(p,"Costo por persona en CLP",d["costo_clp"] if d else "")
        self.rotulo(vista,"VISTA PREVIA",14,"acento",fuente="Segoe UI Semibold").pack(anchor="w")
        self.linea(vista,20)
        titulo=self.rotulo(vista,tam=30,fuente="Georgia",wraplength=340,justify="left")
        titulo.pack(anchor="w")
        contenido=self.rotulo(vista,tam=17,wraplength=340,justify="left")
        contenido.pack(anchor="w",pady=12)
        self.linea(vista,16)
        fila=self.fila(vista)
        self.rotulo(fila,"Por persona",15,"suave").pack(side="left")
        precio=self.rotulo(fila,tam=23,fuente="Segoe UI Semibold")
        precio.pack(side="right")
        def actualizar(*args):
            titulo.configure(text=nombre.get().strip() or "Nombre del destino")
            contenido.configure(text=desc.get("1.0","end-1c").strip() or "Sin descripción")
            try:
                valor=pesos(numero(costo))
            except ValueError:
                valor="—"
            precio.configure(text=valor)
            self.refrescar_area()
        def descripcion(event):
            if desc.edit_modified():
                desc.edit_modified(False)
                actualizar()
        desc.bind("<<Modified>>",descripcion)
        for campo in (nombre,costo):
            campo.valor=tk.StringVar(value=campo.get())
            campo.configure(textvariable=campo.valor)
            campo.valor.trace_add("write",lambda *args:p.after_idle(actualizar))
        actualizar()
        def guardar():
            self.s.guardar_destino(nombre.get(),numero(costo),desc.get("1.0","end-1c"),d["id"] if d else None,anterior=d)
            self.destinos()
        self.pie_ficha("Guardar y activar",guardar,self.destinos)
        nombre.focus_set()

    def baja(self,uid,paquete,anterior=None):
        aviso = ("Sin reservas, el paquete se eliminará. Con historial se archivará." if paquete
                 else "Sin itinerarios asociados, el destino se eliminará. Si está en uso se desactivará.")
        if self.dialogo("¿Retirar del catálogo?",aviso,"Retirar","Volver"):
            resultado = self.s.archivar(uid,revision=anterior["revision"]) if paquete else self.s.retirar(uid,anterior=anterior)
            self.dialogo("Catálogo", resultado)
            self.paquetes() if paquete else self.destinos()

    def paquetes(self):
        self.pagina("Paquetes turísticos","Paquetes",("Nuevo paquete",self.editar_paquete))
        for v in self.s.paquetes():
            acciones=() if v["estado"]!="publicado" else (
                lambda x=v:self.editar_paquete(x), lambda x=v:self.baja(x["id"],True,x))
            p=self.registro(v["nombre"]+" · "+v["estado"],*acciones)
            self.texto(p,f"{v['inicio']} al {v['fin']}    ·    {v['vendidas']} de {v['capacidad']} plazas vendidas")
            self.texto(p," / ".join(d["nombre"]+("" if d["activo"] else " (inactivo)") for d in v["tramos"])+"   ·   "+pesos(sum(d["costo_clp"] for d in v["tramos"])))

    def editar_paquete(self,v=None):
        p,ruta=self.ficha("Editar paquete" if v else "Nuevo paquete","Paquetes")
        nombre=self.dato(p,"Nombre del viaje",v["nombre"] if v else "")
        fila=self.fila(p)
        columnas=[self.marco(fila) for _ in range(2)]
        for columna in columnas:
            columna.pack(side="left",fill="x",expand=True)
        inicio=self.dato(columnas[0],"Salida · AAAA-MM-DD",v["inicio"] if v else "")
        fin=self.dato(columnas[1],"Regreso · AAAA-MM-DD",v["fin"] if v else "")
        cap=self.dato(p,"Plazas totales",v["capacidad"] if v else "")
        vendidas=v["vendidas"] if v else 0
        cupos=self.rotulo(p,tono="suave")
        cupos.pack(anchor="w",padx=6)
        def disponibilidad(*args):
            try:
                libres=numero(cap.valor)-vendidas
                texto=f"{vendidas} vendidas · {libres} disponibles" if libres>=0 else f"Ya se vendieron {vendidas} plazas"
            except ValueError:
                texto="Ingresa el número de plazas"
            cupos.configure(text=texto)
        cap.valor=tk.StringVar(value=cap.get())
        cap.configure(textvariable=cap.valor)
        cap.valor.trace_add("write",disponibilidad)
        disponibilidad()
        ids=[d["id"] for d in v["tramos"]] if v else []
        opciones={d["id"]:d for d in self.s.destinos() if d["activo"] or d["id"] in ids}
        bloqueado=v and v["con_historial"]
        self.rotulo(ruta,"Orden de visita",24,fuente="Georgia").pack(anchor="w",pady=(0,14))
        if bloqueado:
            for campo in (nombre,inicio,fin):
                campo.configure(state="readonly",takefocus=False)
                self.color(campo,**campo.colores,readonlybackground="lado")
            self.rotulo(ruta,"El historial mantiene el viaje original, incluso si todas las reservas se cancelaron. Solo puedes ajustar las plazas. "
                        "Para cambiar el nombre, las fechas o el recorrido, crea otro paquete.",
                        15,"suave",wraplength=330,justify="left").pack(anchor="w",pady=5)
        else:
            disponibles=[]
            selector=ttk.Combobox(ruta,state="readonly",font=("Segoe UI",-16),width=14)
            selector.pack(fill="x",pady=(0,10))
            def agregar(event):
                indice=selector.current()
                if 0<=indice<len(disponibles):
                    modificar(disponibles[indice])
            selector.bind("<<ComboboxSelected>>",agregar)
            selector.bind("<MouseWheel>",lambda event:"break")
        lista=self.fila(ruta)
        resumen=self.marco(ruta,pady=20)
        resumen.pack(fill="x",side="bottom")
        self.rotulo(resumen,"Precio por persona",16,fuente="Segoe UI Semibold").pack(side="left")
        total=self.rotulo(resumen,tam=24,fuente="Segoe UI Semibold")
        total.pack(side="right")
        def modificar(uid):
            if uid in ids:
                ids.remove(uid)
            else:
                ids.append(uid)
            actualizar()
        def actualizar():
            for w in lista.winfo_children():
                w.destroy()
            if not bloqueado:
                disponibles[:]=[i for i,d in opciones.items() if d["activo"] and i not in ids]
                selector.configure(values=[opciones[i]["nombre"] for i in disponibles],
                                   state="readonly" if disponibles else "disabled")
                selector.set("Añadir destino" if disponibles else "Sin más destinos disponibles")
            if len(ids)<2:
                self.rotulo(lista,"Añade al menos dos destinos.",15,"suave").pack(anchor="w",pady=8)
            for n,i in enumerate(ids,1):
                d=opciones[i]
                f=self.fila(lista)
                self.rotulo(f,f"{n:02}",15,"acento").pack(side="left",padx=(0,12),pady=14)
                if not bloqueado:
                    self.accion(f,"Quitar",lambda uid=i:modificar(uid),"retirar").pack(side="right")
                self.rotulo(f,pesos(d["costo_clp"]),15).pack(side="right",padx=5)
                self.rotulo(f,d["nombre"]+("" if d["activo"] else " (inactivo)"),16,
                            wraplength=150,justify="left").pack(side="left")
                self.linea(lista,0)
            total.configure(text=pesos(sum(opciones[i]["costo_clp"] for i in ids)))
            self.refrescar_area()
        actualizar()
        def guardar():
            self.s.guardar_paquete(nombre.get(),inicio.get(),fin.get(),numero(cap),ids,v["id"] if v else None,
                                    revision=v["revision"] if v else None)
            self.paquetes()
        self.pie_ficha("Guardar cambios" if v else "Guardar",guardar,self.paquetes)
        (cap if bloqueado else nombre).focus_set()

def numero(e):
    if not e.get().strip().isdecimal():
        raise ValueError("Ingresa una cantidad entera positiva")
    return int(e.get())

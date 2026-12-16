import sqlite3
import tkinter as tk
from tkinter import ttk,messagebox,simpledialog
try:
    import customtkinter as ctk
except ImportError:
    ctk=None

VERDE="#123F37"
CREMA="#F8F3E9"
PAPEL="#FFFDF8"
TIERRA="#A7432A"
GRIS="#49685E"

def pesos(n):
    return f"${n:,}".replace(",",".")

def ventana():
    if ctk:
        ctk.set_appearance_mode("light")
        return ctk.CTk()
    return tk.Tk()

class Aplicacion:
    def __init__(self,root,s):
        self.root,self.s=root,s
        root.title("Viajes Aventura")
        root.geometry("1040x700")
        root.minsize(820,550)
        self.rol=None
        self.filtro=""
        estilo=ttk.Style(root)
        estilo.theme_use("clam")
        estilo.configure("TButton",foreground="white",background=TIERRA,padding=8,font=("Segoe UI",10))
        estilo.map("TButton",background=[("active",VERDE)])
        self.login()

    def ejecutar(self,fn):
        try:
            fn()
        except sqlite3.IntegrityError:
            messagebox.showwarning("Revisa los datos","Comprueba los destinos, las fechas y las plazas ya vendidas.")
        except (ValueError,PermissionError) as e:
            messagebox.showwarning("Viajes Aventura",str(e))
        except sqlite3.Error:
            messagebox.showwarning("Base de datos","No se pudo guardar. Revisa el archivo y vuelve a intentarlo.")

    def boton(self,p,texto,fn,lado="left"):
        kw=dict(text=texto,command=lambda:self.ejecutar(fn))
        if ctk:
            b=ctk.CTkButton(p,**kw,fg_color=TIERRA,hover_color="#833821",corner_radius=5,
                             height=34,width=max(86,len(texto)*8+26),font=("Segoe UI",14))
        else:
            b=ttk.Button(p,**kw)
        b.pack(side=lado,padx=4,pady=5)
        return b

    def texto(self,p,t,tam=11,color=VERDE,serif=False,lado="top"):
        tk.Label(p,text=t,fg=color,bg=p["bg"],font=("Georgia" if serif else "Segoe UI",tam),
                 anchor="w",justify="left",wraplength=680).pack(side=lado,anchor="w",padx=6,pady=2)

    def fila(self,p):
        f=tk.Frame(p,bg=p["bg"])
        f.pack(fill="x")
        return f

    def entrada(self,p,etiqueta,valor="",oculta=False):
        self.texto(p,etiqueta,10,GRIS)
        e=ttk.Entry(p,font=("Segoe UI",12),show="*" if oculta else "")
        e.insert(0,str(valor))
        e.pack(fill="x",padx=6,pady=(0,6),ipady=3)
        return e

    def pagina(self,titulo):
        for x in self.root.winfo_children():
            if isinstance(x,tk.Frame):
                x.destroy()
        base=tk.Frame(self.root,bg=CREMA)
        base.pack(fill="both",expand=True)
        barra=tk.Frame(base,bg=VERDE,padx=20,pady=12)
        barra.pack(fill="x")
        self.texto(barra,"Viajes Aventura",20,CREMA,True,"left")
        if self.rol:
            self.boton(barra,"Salir",self.login,"right")
            menu=[("Destinos",self.destinos),("Paquetes",self.paquetes),("Resumen",self.resumen)] if self.rol=="administrador" else [("Explorar",self.catalogo),("Mis reservas",self.historial)]
            for t,fn in reversed(menu):
                self.boton(barra,t,fn,"right")
        canvas=tk.Canvas(base,bg=CREMA,highlightthickness=0)
        scroll=ttk.Scrollbar(base,command=canvas.yview)
        scroll.pack(side="right",fill="y")
        canvas.pack(fill="both",expand=True)
        canvas.configure(yscrollcommand=scroll.set)
        self.body=tk.Frame(canvas,bg=CREMA,padx=32,pady=20)
        item=canvas.create_window(0,0,window=self.body,anchor="nw")
        canvas.bind("<Configure>",lambda e:canvas.itemconfigure(item,width=e.width))
        self.body.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
        self.root.bind("<MouseWheel>",lambda e:canvas.yview_scroll(-int(e.delta/120),"units"))
        self.texto(self.body,titulo,26,VERDE,True)

    def tarjeta(self,titulo):
        p=tk.Frame(self.body,bg=PAPEL,padx=18,pady=12,highlightbackground="#E5DCCB",highlightthickness=1)
        p.pack(fill="x",pady=8)
        self.texto(p,titulo,16,VERDE,True)
        return p

    def login(self,registro=False):
        self.s.salir()
        self.rol=None
        self.filtro=""
        self.pagina("Descubre Chile")
        p=self.tarjeta("Crear cuenta" if registro else "Iniciar sesión")
        if registro:
            nombre=self.entrada(p,"Nombre")
        correo=self.entrada(p,"Correo electrónico")
        clave=self.entrada(p,"Contraseña · mínimo 12 caracteres",oculta=True)
        def aceptar():
            if registro:
                self.s.registrar(nombre.get(),correo.get(),clave.get())
            self.rol=self.s.entrar(correo.get(),clave.get())
            self.resumen() if self.rol=="administrador" else self.catalogo()
        f=self.fila(p)
        self.boton(f,"Registrarme" if registro else "Entrar",aceptar)
        self.boton(f,"Volver" if registro else "Crear cuenta",lambda:self.login(not registro))
        clave.bind("<Return>",lambda e:self.ejecutar(aceptar))

    def catalogo(self):
        self.pagina("Próximas salidas")
        e=self.entrada(self.body,"Buscar por viaje o destino",self.filtro)
        def filtrar():
            self.filtro=e.get()
            self.catalogo()
        e.bind("<Return>",lambda ev:self.ejecutar(filtrar))
        self.boton(self.fila(self.body),"Buscar",filtrar)
        filas=self.s.catalogo(self.filtro)
        if not filas:
            self.texto(self.body,"No hay viajes que coincidan con tu búsqueda.")
        for v in filas:
            p=self.tarjeta(v["nombre"])
            self.texto(p,"   /   ".join(d["nombre"] for d in v["tramos"]))
            self.texto(p,f"{v['inicio']} al {v['fin']}    ·    {v['libres']} plazas libres",10,GRIS)
            f=self.fila(p)
            self.texto(f,pesos(v["precio_clp"])+" por persona",14,TIERRA,True,"left")
            if v["libres"]:
                self.boton(f,"Reservar",lambda x=v:self.reservar(x),"right")

    def reservar(self,v):
        n=simpledialog.askinteger(v["nombre"],"Cantidad de plazas",minvalue=1,parent=self.root)
        if n and messagebox.askyesno("Confirmar reserva",f"{v['nombre']} · {v['inicio']}\n{n} plazas por {pesos(n*v['precio_clp'])} en total. ¿Confirmar?"):
            try:
                self.s.reservar(v["id"],n,v["precio_clp"])
            except ValueError:
                self.catalogo()
                raise
            self.historial()

    def historial(self):
        self.pagina("Mis reservas")
        self.listado(self.s.historial())

    def resumen(self):
        self.pagina("Resumen de reservas")
        filas,n,total=self.s.resumen()
        self.texto(self.body,f"{n} plazas confirmadas    ·    {pesos(total)} en reservas",15,TIERRA)
        self.listado(filas,True)

    def listado(self,filas,admin=False):
        if not filas:
            self.texto(self.body,"Aún no hay reservas.")
        for r in filas:
            p=self.tarjeta(f"Reserva {r['id']}  ·  {r['nombre']}")
            estado="Cancelada por la agencia" if r["estado"]=="agencia" else r["estado"].capitalize()
            self.texto(p,f"{r['titular']}    ·    {r['inicio']} al {r['fin']}    ·    {estado}")
            self.texto(p,"   /   ".join(d["destino"]+" "+pesos(d["tarifa"]) for d in r["detalle"]),10,GRIS)
            self.texto(p,f"{r['plazas']} plazas    ·    {pesos(r['total_clp'])}",13,TIERRA)
            if r["motivo"]:
                self.texto(p,f"{r['motivo']} · {r['cancelada_utc']} UTC · A devolver {pesos(r['devolucion_clp'])}")
            if r["estado"]=="confirmada":
                self.boton(self.fila(p),"Cancelar reserva",lambda rid=r["id"]:self.cancelar(rid,admin))

    def cancelar(self,rid,admin):
        motivo=None
        if admin:
            motivo=simpledialog.askstring("Cancelar","Motivo de la agencia")
            if motivo is None:
                return
        if messagebox.askyesno("Cancelar",f"¿Cancelar la reserva {rid}?"):
            self.s.cancelar(rid,motivo)
            self.resumen() if admin else self.historial()

    def destinos(self):
        self.pagina("Destinos de Chile")
        self.boton(self.fila(self.body),"Nuevo destino",self.editar_destino)
        for d in self.s.destinos():
            p=self.tarjeta(d["nombre"]+(" · Inactivo" if not d["activo"] else ""))
            self.texto(p,pesos(d["costo_clp"])+"   "+d["descripcion"])
            f=self.fila(p)
            self.boton(f,"Editar",lambda x=d:self.editar_destino(x))
            if d["activo"]:
                self.boton(f,"Retirar",lambda x=d:self.baja(x["id"],False))

    def editar_destino(self,d=None):
        self.pagina("Datos del destino")
        p=self.tarjeta("Chile")
        nombre=self.entrada(p,"Destino",d["nombre"] if d else "")
        costo=self.entrada(p,"Costo por persona en CLP",d["costo_clp"] if d else "")
        desc=self.entrada(p,"Descripción",d["descripcion"] if d else "")
        def guardar():
            self.s.guardar_destino(nombre.get(),numero(costo),desc.get(),d["id"] if d else None)
            self.destinos()
        self.boton(self.fila(p),"Guardar y activar",guardar)

    def baja(self,uid,paquete):
        aviso = ("Sin reservas, el paquete se eliminará. Con historial se archivará." if paquete
                 else "Sin itinerarios asociados, el destino se eliminará. Si está en uso se desactivará.")
        if messagebox.askyesno("Retirar", aviso + "\n¿Continuar?"):
            resultado = self.s.archivar(uid) if paquete else self.s.retirar(uid)
            messagebox.showinfo("Catálogo", resultado)
            self.paquetes() if paquete else self.destinos()

    def paquetes(self):
        self.pagina("Paquetes turísticos")
        self.boton(self.fila(self.body),"Nuevo paquete",self.editar_paquete)
        for v in self.s.paquetes():
            p=self.tarjeta(v["nombre"]+" · "+v["estado"])
            self.texto(p,f"{v['inicio']} al {v['fin']}    ·    {v['vendidas']} de {v['capacidad']} plazas vendidas")
            self.texto(p," / ".join(d["nombre"]+("" if d["activo"] else " (inactivo)") for d in v["tramos"])+"   ·   "+pesos(sum(d["costo_clp"] for d in v["tramos"])))
            if v["estado"]=="publicado":
                f=self.fila(p)
                self.boton(f,"Editar",lambda x=v:self.editar_paquete(x))
                self.boton(f,"Retirar",lambda x=v:self.baja(x["id"],True))

    def editar_paquete(self,v=None):
        self.pagina("Datos del viaje")
        p=self.tarjeta("Salida")
        nombre,inicio,fin,cap=[self.entrada(p,t,v[k] if v else "") for t,k in
                               [("Nombre","nombre"),("Inicio · AAAA-MM-DD","inicio"),("Fin · AAAA-MM-DD","fin"),("Plazas","capacidad")]]
        ids=[d["id"] for d in v["tramos"]] if v else []
        self.texto(p,"Destinos en orden de visita",11,TIERRA)
        total=tk.StringVar()
        opciones={d["id"]:d for d in self.s.destinos() if d["activo"] or d["id"] in ids}
        def actualizar():
            total.set(" / ".join(opciones[i]["nombre"] for i in ids)+"   ·   "+pesos(sum(opciones[i]["costo_clp"] for i in ids)))
        def alternar(i):
            ids.remove(i) if i in ids else ids.append(i)
            actualizar()
        for i,d in opciones.items():
            var=tk.BooleanVar(value=i in ids)
            b=ttk.Checkbutton(p,text=d["nombre"],variable=var,command=lambda x=i:alternar(x))
            b.var=var
            b.pack(anchor="w",padx=6)
        actualizar()
        tk.Label(p,textvariable=total,bg=PAPEL,fg=VERDE,wraplength=640).pack(anchor="w")
        def guardar():
            self.s.guardar_paquete(nombre.get(),inicio.get(),fin.get(),numero(cap),ids,v["id"] if v else None)
            self.paquetes()
        self.boton(self.fila(p),"Guardar",guardar)

def numero(e):
    if not e.get().strip().isdecimal():
        raise ValueError("Ingresa una cantidad entera positiva")
    return int(e.get())

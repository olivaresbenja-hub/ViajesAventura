from datetime import date
from hashlib import pbkdf2_hmac
import hmac
import re
import secrets
import time
from modelos import Administrador,Cliente
import reglas_benjamin as reglas

def derivar(clave,sal):
    return pbkdf2_hmac("sha256",clave.encode(),sal,600_000)

class Servicios:
    def __init__(self, repo, reloj=time.time):
        self._r = repo
        self._id = None
        self._reloj = reloj

    def registrar(self,nombre,correo,clave):
        nombre,correo = nombre.strip(),correo.strip().lower()
        if not 1 <= len(nombre) <= 80 or len(correo)>254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+",correo):
            raise ValueError("Revisa el nombre y el correo")
        if not 12 <= len(clave) <= 128 or not clave.strip():
            raise ValueError("Usa de 12 a 128 caracteres para la contraseña")
        sal = secrets.token_bytes(16)
        with self._r.escritura():
            if self._r.usuario(correo):
                raise ValueError("Correo ya registrado")
            return self._r.alta(nombre,correo,sal,derivar(clave,sal),"cliente")

    def salir(self):
        self._id = None

    def entrar(self,correo,clave):
        self.salir()
        with self._r.escritura():
            u = self._r.usuario(correo.strip().lower())
            ahora = int(self._reloj())
            actual = derivar(clave[:129], u["sal"] if u else bytes(16))
            if u and u["activo"] and ahora >= u["bloqueo"]:
                if hmac.compare_digest(actual,u["clave_hash"]):
                    self._r.intentos(u["id"],0,0)
                    self._id = u["id"]
                    return u["rol"]
                n = u["fallos"] + 1
                self._r.intentos(u["id"],0 if n>=5 else n,ahora+300 if n>=5 else 0)
        raise PermissionError("Acceso rechazado. Tras 5 fallos espera 5 minutos.")

    def _exigir(self,accion):
        fila = self._r.rol(self._id)
        if fila:
            usuario = {"administrador":Administrador,"cliente":Cliente}[fila["rol"]](self._id)
            if usuario.permite(accion):
                return usuario.id
        raise PermissionError("Sin permiso")

    def destinos(self):
        self._exigir("gestionar_catalogo")
        return self._r.destinos()

    def guardar_destino(self,nombre,costo,descripcion="",uid=None,activo=True):
        self._exigir("gestionar_catalogo")
        nombre = " ".join(nombre.split())
        if not nombre or type(costo) is not int or not 1<=costo<=10**9:
            raise ValueError("Indica nombre y costo positivo en CLP")
        with self._r.escritura():
            if any(x["id"]!=uid and x["nombre"].casefold()==nombre.casefold() for x in self._r.destinos()):
                raise ValueError("Destino repetido")
            return self._r.destino(uid,nombre,costo,descripcion.strip(),activo)

    def retirar(self,uid):
        self._exigir("gestionar_catalogo")
        with self._r.escritura():
            self._r.retirar(uid)

    def paquetes(self):
        self._exigir("gestionar_catalogo")
        return [dict(p,tramos=self._r.tramos(p["id"])) for p in self._r.paquetes()]

    def guardar_paquete(self,nombre,inicio,fin,capacidad,destinos,uid=None):
        self._exigir("gestionar_catalogo")
        if not nombre.strip() or not 2<=len(destinos)<=100 or len(set(destinos))!=len(destinos):
            raise ValueError("Indica nombre y al menos dos destinos distintos")
        if not 1<=capacidad<=10000 or not date.today()<date.fromisoformat(inicio)<=date.fromisoformat(fin):
            raise ValueError("Revisa la capacidad y las fechas futuras")
        with self._r.escritura():
            return self._r.paquete(uid,nombre.strip(),inicio,fin,capacidad,list(destinos))

    def archivar(self,uid):
        self._exigir("gestionar_catalogo")
        with self._r.escritura():
            self._r.archivar(uid)

    def catalogo(self,filtro=""):
        self._exigir("reservar")
        filas=[]
        for p in self._r.oferta():
            ruta = self._r.tramos(p["id"])
            if filtro.casefold().strip() in " ".join([p["nombre"]]+[d["nombre"] for d in ruta]).casefold():
                filas.append(dict(p,tramos=ruta))
        return filas

    def reservar(self,uid,plazas,precio_visto):
        with self._r.escritura():
            cliente = self._exigir("reservar")
            p = self._r.disponible(uid)
            if not p or precio_visto!=p["precio_clp"]:
                raise ValueError("La oferta cambió. Actualiza y confirma el nuevo precio.")
            if type(plazas) is not int or plazas<1:
                raise ValueError("Solicita al menos una plaza")
            resultado = reglas.validar_cupos(plazas,p["libres"])
            if resultado is NotImplemented and plazas>p["libres"]:
                raise ValueError(f"Solo quedan {p['libres']} plazas disponibles")
            return self._r.confirmar(cliente,uid,plazas,p["precio_clp"])

    def historial(self):
        return self._r.historial(self._exigir("historial_propio"))

    def resumen(self):
        self._exigir("supervisar_reservas")
        filas = self._r.historial(None)
        ventas = [r for r in filas if r["estado"]=="confirmada"]
        return filas,sum(r["plazas"] for r in ventas),sum(r["total_clp"] for r in ventas)

    def cancelar(self,rid,motivo=None):
        with self._r.escritura():
            if motivo is None:
                cliente = self._exigir("cancelar_propia")
            else:
                self._exigir("supervisar_reservas")
                cliente = None
                if not motivo.strip():
                    raise ValueError("Indica el motivo")
            r = self._r.buscar_reserva(rid,cliente)
            if not r:
                raise PermissionError("Reserva no disponible")
            hoy,salida = date.today(),date.fromisoformat(r["inicio"])
            if reglas.validar_cancelacion(r["estado"],hoy,salida) is NotImplemented:
                if r["estado"]!="confirmada":
                    raise ValueError("Esta reserva ya estaba cancelada")
                if hoy>=salida:
                    raise ValueError("La salida ya comenzó")
            self._r.cancelar(rid,"agencia" if motivo else "cancelada",motivo)

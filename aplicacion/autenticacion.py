from hashlib import pbkdf2_hmac
import hmac
import re
import secrets
import time
from modelos import Administrador,Cliente,AgenteVentas
import reglas_benjamin as reglas

def correo_valido(correo):
    local, _, dominio = correo.partition("@")
    if len(correo) > 254 or not 1 <= len(local) <= 64:
        return False
    if not all(re.fullmatch(r"[a-z0-9!#$%&'*+/=?^_{}|~\x60-]+", parte)
               for parte in local.split(".")):
        return False
    etiquetas = dominio.split(".")
    return (len(etiquetas) >= 2 and bool(re.fullmatch("[a-z]{2,63}", etiquetas[-1]))
            and all(re.fullmatch("[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?", parte)
                    for parte in etiquetas[:-1]))


def derivar(clave,sal):
    return pbkdf2_hmac("sha256",clave.encode(),sal,600_000)

class Autenticacion:
    def __init__(self, repo, reloj=time.time):
        self._r = repo.usuarios
        self._escritura = repo.escritura
        self._id = None
        self._reloj = reloj

    def registrar(self,nombre,correo,clave):
        return self._crear(nombre, correo, clave, "cliente")

    def crear_administrador(self, nombre, correo, clave):
        return self._crear(nombre, correo, clave, "administrador")

    def _crear(self, nombre, correo, clave, rol):
        nombre,correo = nombre.strip(),correo.strip().lower()
        if not 1 <= len(nombre) <= 80 or not correo_valido(correo):
            raise ValueError("Revisa el nombre y el correo")
        reglas.validar_contrasena(clave)
        sal = secrets.token_bytes(16)
        with self._escritura():
            if rol == "administrador" and self._r.hay_usuarios():
                raise PermissionError("La instalación ya tiene usuarios")
            if self._r.correo_ocupado(correo):
                raise ValueError("Correo ya registrado")
            return self._r.alta(nombre,correo,sal,derivar(clave,sal),rol)

    def salir(self):
        self._id = None

    def entrar(self,correo,clave):
        self.salir()
        with self._escritura():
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

    def usuario(self):
        fila = self._r.rol(self._id)
        if fila:
            return {"administrador":Administrador,"cliente":Cliente,"agente":AgenteVentas}[fila["rol"]](self._id)
        raise PermissionError("Sin permiso")

    def exigir(self,accion):
        usuario = self.usuario()
        if not usuario.permite(accion):
            raise PermissionError("Sin permiso")
        return usuario.id

from modelos import Destino


class Destinos:
    def __init__(self, repo, sesion):
        self.repo = repo.destinos
        self.escritura = repo.escritura
        self.sesion = sesion

    def listar(self):
        self.sesion.exigir("gestionar_catalogo")
        return self.repo.destinos()

    def comprobar_ficha(self, uid, anterior):
        actuales = self.repo.destinos()
        if uid is not None:
            actual = next((d for d in actuales if d["id"] == uid), None)
            if actual is None:
                raise ValueError("El destino ya no existe")
            if anterior is not None and dict(actual) != dict(anterior):
                raise ValueError("El destino cambió. Vuelve al listado y abre la ficha actual.")
        return actuales

    def guardar(self, nombre, costo, descripcion="", uid=None, activo=True, *, anterior=None):
        with self.escritura():
            self.sesion.exigir("gestionar_catalogo")
            destino = Destino(" ".join(nombre.split()), costo, activo)
            actuales = self.comprobar_ficha(uid, anterior)
            if any(d["id"] != uid and d["nombre"].casefold() == destino.nombre.casefold()
                   for d in actuales):
                raise ValueError("Destino repetido")
            return self.repo.destino(uid, destino.nombre, destino.costo_clp, descripcion.strip(), activo)

    def retirar(self, uid, *, anterior=None):
        with self.escritura():
            self.sesion.exigir("gestionar_catalogo")
            self.comprobar_ficha(uid, anterior)
            usos = self.repo.usos(uid)
            self.repo.retirar(uid, usos > 0)
            if usos:
                return f"Destino desactivado. Itinerarios asociados: {usos}."
            return "Destino eliminado."

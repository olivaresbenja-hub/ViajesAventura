from modelos import Destino


class Destinos:
    def __init__(self, repo, sesion):
        self.repo = repo.destinos
        self.escritura = repo.escritura
        self.sesion = sesion

    def listar(self):
        self.sesion.exigir("gestionar_catalogo")
        return self.repo.destinos()

    def guardar(self, nombre, costo, descripcion="", uid=None, activo=True):
        with self.escritura():
            self.sesion.exigir("gestionar_catalogo")
            destino = Destino(" ".join(nombre.split()), costo, activo)
            actuales = self.repo.destinos()
            if uid is not None and not any(d["id"] == uid for d in actuales):
                raise ValueError("El destino ya no existe")
            if any(d["id"] != uid and d["nombre"].casefold() == destino.nombre.casefold()
                   for d in actuales):
                raise ValueError("Destino repetido")
            return self.repo.destino(uid, destino.nombre, destino.costo_clp, descripcion.strip(), activo)

    def retirar(self, uid):
        with self.escritura():
            self.sesion.exigir("gestionar_catalogo")
            usos = self.repo.usos(uid)
            self.repo.retirar(uid, usos > 0)
            if usos:
                return f"Destino desactivado. Itinerarios asociados: {usos}."
            return "Destino eliminado."

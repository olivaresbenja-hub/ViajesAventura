from datetime import date
from modelos import Paquete


class Paquetes:
    def __init__(self, repo, sesion):
        self.repo = repo.paquetes
        self.escritura = repo.escritura
        self.sesion = sesion

    def listar(self):
        self.sesion.exigir("gestionar_catalogo")
        return [dict(p, tramos=self.repo.tramos(p["id"])) for p in self.repo.paquetes()]

    def guardar(self, nombre, inicio, fin, capacidad, destinos, uid=None, *, revision=None):
        with self.escritura():
            self.sesion.exigir("gestionar_catalogo")
            if uid is not None:
                self.repo.comprobar_revision(uid, revision)
            if not 2 <= len(destinos) <= 100 or len(set(destinos)) != len(destinos):
                raise ValueError("Selecciona entre 2 y 100 destinos distintos")
            try:
                salida, regreso = date.fromisoformat(inicio), date.fromisoformat(fin)
            except ValueError:
                raise ValueError("Ingresa fechas válidas en formato AAAA-MM-DD") from None
            ruta = self.repo.ruta(destinos)
            viaje = Paquete(nombre.strip(), salida, regreso, capacidad, ruta, self.repo.vendidas(uid))
            viaje.validar_salida(date.today())
            return self.repo.paquete(uid, viaje.nombre, salida.isoformat(), regreso.isoformat(),
                                     viaje.capacidad, list(destinos))

    def retirar(self, uid, *, revision):
        with self.escritura():
            self.sesion.exigir("gestionar_catalogo")
            self.repo.comprobar_revision(uid, revision)
            cantidad = self.repo.contar_reservas(uid)
            self.repo.retirar(uid, cantidad > 0)
            if cantidad:
                return f"Paquete archivado. Reservas conservadas: {cantidad}."
            return "Paquete eliminado."

    def catalogo(self, filtro=""):
        self.sesion.exigir("consultar_oferta")
        filas = []
        for p in self.repo.oferta():
            ruta = self.repo.tramos(p["id"])
            texto = " ".join([p["nombre"]] + [d["nombre"] for d in ruta])
            if filtro.casefold().strip() in texto.casefold():
                filas.append(dict(p, tramos=ruta))
        return filas

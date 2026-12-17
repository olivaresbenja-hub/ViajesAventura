from aplicacion.autenticacion import correo_valido


class Reservas:
    def __init__(self, repo, sesion, hoy):
        self.repo = repo.reservas
        self.usuarios = repo.usuarios
        self.paquetes = repo.paquetes
        self.escritura = repo.escritura
        self.sesion = sesion
        self.hoy = hoy

    def reservar(self, uid, plazas, precio_visto, *, oferta=None):
        with self.escritura():
            autor = self.sesion.exigir("reservar")
            return self._confirmar(self.repo.titular(autor), autor, uid, plazas, precio_visto, oferta)

    def buscar_cliente(self, correo):
        self.sesion.exigir("atender_cliente")
        return self.usuarios.ficha(correo.strip().lower())

    def crear_ficha(self, nombre, correo):
        with self.escritura():
            self.sesion.exigir("atender_cliente")
            nombre, correo = nombre.strip(), correo.strip().lower()
            if not 1 <= len(nombre) <= 80 or not correo_valido(correo):
                raise ValueError("Revisa el nombre y el correo")
            if self.usuarios.correo_ocupado(correo):
                raise ValueError("Correo no disponible")
            return self.usuarios.nueva_ficha(nombre, correo)

    def vender(self, ficha, plazas, oferta):
        with self.escritura():
            autor = self.sesion.exigir("venta_asistida")
            actual = self.usuarios.ficha(ficha["correo"])
            if not actual or dict(actual) != dict(ficha):
                raise ValueError("Vuelve a seleccionar al cliente")
            return self._confirmar(actual["id"], autor, oferta["id"], plazas, oferta["precio_clp"], oferta)

    def mis_ventas(self):
        return self.repo.historial(None, agente=self.sesion.exigir("mis_ventas"))

    def _confirmar(self, cliente, autor, uid, plazas, precio_visto, oferta):
        paquete = self.paquetes.disponible(uid)
        if paquete is None:
            raise ValueError("La salida ya no está disponible")
        precio = paquete.reservar(plazas, precio_visto, self.hoy())
        if oferta is not None:
            ruta = tuple((d["id"], d["nombre"], d["costo_clp"]) for d in oferta["tramos"])
            actual = tuple((d["id"], d["nombre"], d["costo_clp"]) for d in self.paquetes.tramos(uid))
            if (oferta["id"] != uid or oferta["nombre"] != paquete.nombre
                    or oferta["inicio"] != paquete.inicio.isoformat()
                    or oferta["fin"] != paquete.fin.isoformat()
                    or oferta["precio_clp"] != precio or ruta != actual):
                raise ValueError("El viaje cambió. Revisa las fechas, la ruta y el precio antes de confirmar.")
        return self.repo.confirmar(cliente, uid, plazas, precio, autor)

    def historial(self):
        return self.repo.historial(self.sesion.exigir("historial_propio"))

    def resumen(self):
        self.sesion.exigir("supervisar_reservas")
        filas = self.repo.historial(None)
        ventas = [r for r in filas if r["estado"] == "confirmada"]
        return filas, sum(r["plazas"] for r in ventas), sum(r["total_clp"] for r in ventas)

    def cancelar(self, rid, motivo=None):
        with self.escritura():
            usuario = self.sesion.usuario()
            if not (usuario.permite("supervisar_reservas") or usuario.permite("cancelar_propia")):
                raise PermissionError("Sin permiso")
            titular = None if usuario.permite("supervisar_reservas") else usuario.id
            reserva = self.repo.buscar_reserva(rid, titular)
            if reserva is None:
                raise PermissionError("Reserva no disponible")
            estado, razon = reserva.cancelar(usuario, self.hoy(), motivo)
            self.repo.cancelar(rid, estado, razon, usuario.id)

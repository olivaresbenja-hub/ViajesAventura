class Reservas:
    def __init__(self, repo, sesion, hoy):
        self.repo = repo.reservas
        self.paquetes = repo.paquetes
        self.escritura = repo.escritura
        self.sesion = sesion
        self.hoy = hoy

    def reservar(self, uid, plazas, precio_visto):
        with self.escritura():
            cliente = self.sesion.exigir("reservar")
            paquete = self.paquetes.disponible(uid)
            if paquete is None:
                raise ValueError("La salida ya no está disponible")
            precio = paquete.reservar(plazas, precio_visto, self.hoy())
            return self.repo.confirmar(cliente, uid, plazas, precio)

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
            titular = None if usuario.permite("supervisar_reservas") else usuario.id
            reserva = self.repo.buscar_reserva(rid, titular)
            if reserva is None:
                raise PermissionError("Reserva no disponible")
            estado, razon = reserva.cancelar(usuario, self.hoy(), motivo)
            self.repo.cancelar(rid, estado, razon, usuario.id)

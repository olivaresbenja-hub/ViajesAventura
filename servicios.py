from datetime import date
from time import time
from aplicacion.autenticacion import Autenticacion, derivar
from aplicacion.destinos import Destinos
from aplicacion.paquetes import Paquetes
from aplicacion.reservas import Reservas


class Servicios:
    """Punto de entrada de la interfaz y las pruebas."""

    def __init__(self, repo, reloj=time):
        sesion = Autenticacion(repo, reloj)
        destinos = Destinos(repo, sesion)
        paquetes = Paquetes(repo, sesion)
        reservas = Reservas(repo, sesion, lambda: date.today())
        self.registrar = sesion.registrar
        self.crear_administrador = sesion.crear_administrador
        self.entrar = sesion.entrar
        self.salir = sesion.salir
        self.destinos = destinos.listar
        self.guardar_destino = destinos.guardar
        self.retirar = destinos.retirar
        self.paquetes = paquetes.listar
        self.guardar_paquete = paquetes.guardar
        self.archivar = paquetes.retirar
        self.catalogo = paquetes.catalogo
        self.reservar = reservas.reservar
        self.buscar_cliente = reservas.buscar_cliente
        self.crear_ficha = reservas.crear_ficha
        self.vender = reservas.vender
        self.mis_ventas = reservas.mis_ventas
        self.historial = reservas.historial
        self.resumen = reservas.resumen
        self.cancelar = reservas.cancelar

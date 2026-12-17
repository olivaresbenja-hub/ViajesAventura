from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
import reglas_benjamin as reglas


@dataclass(frozen=True)
class Reserva:
    id: int
    cliente_id: int | None
    inicio: date
    estado: str

    def cancelar(self, usuario, hoy, motivo=None):
        usuario.puede_cancelar(self, hoy, motivo)
        return usuario.estado_cancelacion, motivo.strip() if motivo else None

@dataclass(frozen=True)
class Usuario(ABC):
    id: int

    @abstractmethod
    def puede_cancelar(self, reserva: Reserva, hoy: date, motivo=None):
        ...

    @abstractmethod
    def permite(self, accion: str) -> bool:
        ...

class Cliente(Usuario):
    estado_cancelacion = "cancelada"

    def puede_cancelar(self, reserva, hoy, motivo=None):
        if reserva.cliente_id != self.id or motivo is not None:
            raise PermissionError("Reserva no disponible")
        return reglas.validar_cancelacion(reserva.estado, hoy, reserva.inicio)

    def permite(self, accion):
        return accion in {"consultar_oferta", "reservar", "historial_propio", "cancelar_propia"}

class AgenteVentas(Usuario):
    def permite(self, accion):
        return accion in {"consultar_oferta", "venta_asistida", "mis_ventas", "atender_cliente"}

    def puede_cancelar(self, reserva, hoy, motivo=None):
        raise PermissionError("El agente no puede cancelar reservas")


class Administrador(Usuario):
    estado_cancelacion = "agencia"

    def puede_cancelar(self, reserva, hoy, motivo=None):
        if not isinstance(motivo, str):
            raise ValueError("Indica el motivo de la cancelación")
        return reglas.validar_cancelacion_agencia(reserva.estado, hoy, reserva.inicio, motivo)

    def permite(self, accion):
        return accion in {"gestionar_catalogo", "supervisar_reservas"}

@dataclass(frozen=True)
class Destino:
    nombre: str
    costo_clp: int
    activo: bool = True

    def __post_init__(self):
        if not self.nombre.strip() or type(self.costo_clp) is not int or not 1 <= self.costo_clp <= 10**9:
            raise ValueError("Indica un nombre y un costo entre 1 y 1.000.000.000 CLP")

    @classmethod
    def desde_fila(cls, fila):
        if fila is None:
            raise ValueError("El destino ya no existe")
        return cls(fila["nombre"], fila["costo_clp"], bool(fila["activo"]))


@dataclass(frozen=True)
class Paquete:
    nombre: str
    inicio: date
    fin: date
    capacidad: int
    ruta: tuple[Destino, ...]
    vendidas: int = 0

    def __post_init__(self):
        if not self.nombre.strip() or not 2 <= len(self.ruta) <= 100:
            raise ValueError("Indica un nombre y entre 2 y 100 destinos")
        if len({d.nombre.casefold() for d in self.ruta}) != len(self.ruta):
            raise ValueError("No repitas destinos en el itinerario")
        if self.fin < self.inicio:
            raise ValueError("La fecha de regreso debe ser igual o posterior a la salida")
        if type(self.capacidad) is not int or not 1 <= self.capacidad <= 10000:
            raise ValueError("La capacidad debe estar entre 1 y 10.000 plazas")
        if self.capacidad < self.vendidas:
            raise ValueError(f"Ya hay {self.vendidas} plazas vendidas")

    @property
    def precio(self):
        return sum(d.costo_clp for d in self.ruta)

    def validar_salida(self, hoy):
        if self.inicio <= hoy or not all(d.activo for d in self.ruta):
            raise ValueError("Se necesita una salida futura con todos sus destinos activos")

    def reservar(self, plazas, precio_visto, hoy):
        self.validar_salida(hoy)
        reglas.validar_cupos(plazas, self.capacidad - self.vendidas)
        if self.precio != precio_visto:
            raise ValueError(f"El precio cambió a {self.precio} CLP por persona. "
                             f"Total actualizado de {self.precio * plazas} CLP. Confirma de nuevo.")
        return self.precio

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date
import reglas_benjamin as reglas


@dataclass(frozen=True)
class Reserva:
    id: int
    cliente_id: int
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
        return accion in {"reservar", "historial_propio", "cancelar_propia"}

class Administrador(Usuario):
    estado_cancelacion = "agencia"

    def puede_cancelar(self, reserva, hoy, motivo=None):
        if not isinstance(motivo, str):
            raise ValueError("Indica el motivo de la cancelación")
        return reglas.validar_cancelacion_agencia(reserva.estado, hoy, reserva.inicio, motivo)

    def permite(self, accion):
        return accion in {"gestionar_catalogo", "supervisar_reservas"}

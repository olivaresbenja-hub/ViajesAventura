from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass(frozen=True)
class Usuario(ABC):
    id: int

    @abstractmethod
    def permite(self, accion: str) -> bool:
        ...

class Cliente(Usuario):
    def permite(self, accion):
        return accion in {"reservar", "historial_propio", "cancelar_propia"}

class Administrador(Usuario):
    def permite(self, accion):
        return accion in {"gestionar_catalogo", "supervisar_reservas"}

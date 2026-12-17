"""RNF05. Ejecutar con python -B medir_catalogo.py. Solo usa datos temporales."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from db import conectar
from demo import crear
from repositorios import Repositorio
from servicios import Servicios


def medir(db):
    claves = crear(db)
    s = Servicios(Repositorio(db))
    def entrar(alias):
        correo = alias + "@viajes.invalid"
        s.entrar(correo, claves[correo])
    entrar("admin")
    inicio = s.paquetes()[0]["inicio"]
    for n in range(3, 1001):
        s.guardar_paquete(f"Viaje {n}", inicio, inicio, 5, [1, 2])
    entrar("ana")
    tiempos = []
    for _ in range(20):
        inicio = perf_counter()
        viajes = s.catalogo()
        tiempos.append(perf_counter() - inicio)
        assert len(viajes) == 1000 and all(len(v["tramos"]) == 2 for v in viajes)
    print("Servicio de catálogo, SQLite temporal, 1.000 paquetes, 2 destinos por viaje.")
    print("Milisegundos por consulta", [round(t * 1000, 2) for t in tiempos])
    cantidad = sum(t < 2 for t in tiempos)
    print(f"{cantidad} de 20 bajo 2 segundos. Mínimo exigido 19.")
    return cantidad >= 19


if __name__ == "__main__":
    with TemporaryDirectory() as carpeta, closing(conectar(Path(carpeta) / "medicion.db")) as db:
        raise SystemExit(0 if medir(db) else 1)

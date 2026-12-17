"""Archivos independientes para la aplicación y para las demostraciones."""
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from uuid import uuid4

from db import conectar, inicializar, migrar
from permisos import asegurar_directorio, crear_archivo_privado
from repositorios import Repositorio
from servicios import Servicios


def carpeta_datos():
    base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".local" / "share")
    return base / "ViajesAventura"


def ruta_base(demo=False):
    return carpeta_datos() / ("demo.db" if demo else "viajes.db")


def abrir_existente(ruta):
    if ruta.parent == carpeta_datos():
        asegurar_directorio(ruta.parent)
    return _abrir_verificado(ruta)


def _abrir_verificado(ruta):
    db = conectar(ruta.resolve().as_uri() + "?mode=rw", uri=True)
    try:
        migrar(db)
        if db.execute("PRAGMA quick_check").fetchone()[0] != "ok":
            raise ValueError("Archivo dañado")
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise ValueError("Existen referencias inválidas")
        if not db.execute("SELECT 1 FROM usuario WHERE rol='administrador' AND activo=1").fetchone():
            raise ValueError("No existe un administrador activo. Revisa el respaldo.")
        return db
    except Exception:
        db.close()
        raise


def preparar_archivo(ruta, preparar, reemplazar=False):
    """Construir primero en el mismo volumen. Publicar solo una base completa."""
    if ruta.exists() and not reemplazar:
        raise FileExistsError("Ya existe la base de datos")
    asegurar_directorio(ruta.parent)
    temporal = ruta.with_name(f"temporal-{uuid4().hex}.db")
    crear_archivo_privado(temporal)
    try:
        with closing(conectar(temporal)) as db:
            resultado = preparar(db)
        with closing(_abrir_verificado(temporal)):
            pass
        if reemplazar and ruta.exists():
            respaldo = ruta.with_name(f"respaldo-{uuid4().hex}.db")
            crear_archivo_privado(respaldo)
            with closing(sqlite3.connect(ruta.resolve().as_uri() + "?mode=ro", uri=True)) as anterior:
                with closing(conectar(respaldo)) as copia:
                    anterior.backup(copia)
            os.replace(temporal, ruta)
        elif os.name == "nt":
            # Windows rechaza el cambio de nombre si otro proceso ya creó la base.
            temporal.rename(ruta)
        else:
            os.link(temporal, ruta)
        return resultado
    finally:
        temporal.unlink(missing_ok=True)


def instalar(nombre, correo, clave):
    def preparar(db):
        inicializar(db)
        Servicios(Repositorio(db)).crear_administrador(nombre, correo, clave)

    preparar_archivo(ruta_base(), preparar)


def importar_demo_anterior(origen):
    def copiar(db):
        with closing(sqlite3.connect(origen.resolve().as_uri() + "?mode=ro", uri=True)) as anterior:
            anterior.backup(db)
        migrar(db)

    if origen.is_file() and not ruta_base(True).exists():
        preparar_archivo(ruta_base(True), copiar)

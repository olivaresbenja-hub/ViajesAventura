from pathlib import Path
import sqlite3
from contextlib import closing
from datetime import datetime
from permisos import crear_archivo_privado

SQL = Path(__file__).parent / "base_datos"

def conectar(ruta, *, uri=False):
    db = sqlite3.connect(ruta, timeout=5, uri=uri)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db

def inicializar(db):
    archivo = SQL / "esquema.sql"
    try:
        db.executescript(archivo.read_text(encoding="utf-8"))
        migrar(db)
    except Exception:
        db.rollback()
        raise


def migrar(db):
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version == 5:
        return
    if version not in (2, 3, 4) or db.in_transaction:
        raise ValueError("Se necesita una base v2, v3 o v4 sin operaciones pendientes")
    ruta = db.execute("PRAGMA database_list").fetchone()[2]
    if ruta and db.execute("SELECT 1 FROM usuario LIMIT 1").fetchone():
        respaldo = Path(ruta).with_suffix(f".v{version}-{datetime.now():%Y%m%d-%H%M%S-%f}.db")
        crear_archivo_privado(respaldo)
        with closing(sqlite3.connect(respaldo)) as copia:
            db.backup(copia)
    sql = "\n".join((SQL / f"v{n}.sql").read_text(encoding="utf-8")
                    for n in range(version + 1, 6))
    # Mantener las referencias de detalle y de las vistas al reemplazar las tablas.
    db.execute("PRAGMA foreign_keys=OFF")
    db.execute("PRAGMA legacy_alter_table=ON")
    try:
        db.executescript("BEGIN IMMEDIATE;\n" + sql)
        if db.execute("PRAGMA foreign_key_check").fetchone():
            raise sqlite3.IntegrityError("Referencias inválidas en la migración")
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.execute("PRAGMA legacy_alter_table=OFF")
        db.execute("PRAGMA foreign_keys=ON")

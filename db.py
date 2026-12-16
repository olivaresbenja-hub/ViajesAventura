from pathlib import Path
import sqlite3

def conectar(ruta):
    db = sqlite3.connect(ruta, timeout=5)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db

def inicializar(db):
    archivo = Path(__file__).parent / "base_datos" / "esquema.sql"
    try:
        db.executescript(archivo.read_text(encoding="utf-8"))
    except Exception:
        db.rollback()
        raise

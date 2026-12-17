import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from db import conectar, migrar, SQL
from repositorios import Repositorio
from servicios import Servicios
from demo import crear


class RevisionPaquete(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = conectar(":memory:")
        cls.addClassCleanup(cls.base.close)
        cls.cuentas = crear(cls.base)

    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        ruta = Path(carpeta.name) / "ventas.db"

        def abrir(copiar=False):
            db = conectar(ruta)
            self.addCleanup(db.close)
            if copiar:
                self.base.backup(db)
            s = Servicios(Repositorio(db))
            correo = "admin@viajes.invalid"
            s.entrar(correo, self.cuentas[correo])
            return s

        self.a = abrir(True)
        self.b = abrir()
        self.p = self.a.paquetes()[1]

    def editar(self, sesion, p, capacidad, ruta=(3,4)):
        sesion.guardar_paquete(p["nombre"], p["inicio"], p["fin"], capacidad, ruta,
                               p["id"], revision=p["revision"])

    def reemplazar(self):
        p = self.p
        self.b.archivar(p["id"], revision=p["revision"])
        nuevo = self.b.guardar_paquete("Otro viaje", p["inicio"], p["fin"], 9, [1,2])
        self.assertEqual(nuevo, p["id"])
        self.assertNotEqual(self.b.paquetes()[1]["revision"], p["revision"])

    def test_rechaza_editar_reemplazo(self):
        self.reemplazar()
        with self.assertRaisesRegex(ValueError, "cambió"):
            self.editar(self.a, self.p, 10)
        actual = self.a.paquetes()[1]
        self.assertEqual((actual["nombre"], actual["capacidad"]), ("Otro viaje", 9))
        self.assertEqual([d["id"] for d in actual["tramos"]], [1,2])

    def test_rechaza_retirar_reemplazo(self):
        self.reemplazar()
        with self.assertRaisesRegex(ValueError, "cambió"):
            self.a.archivar(self.p["id"], revision=self.p["revision"])
        self.assertEqual(self.a.paquetes()[1]["nombre"], "Otro viaje")

    def test_preserva_capacidad_ajena(self):
        self.editar(self.b, self.p, 15)
        with self.assertRaisesRegex(ValueError, "cambió"):
            self.editar(self.a, dict(self.p, nombre="Otro nombre"), self.p["capacidad"])
        actual = self.a.paquetes()[1]
        self.assertEqual(actual["capacidad"], 15)
        self.editar(self.a, dict(actual, nombre="Otro nombre"), 15)
        self.assertEqual(self.b.paquetes()[1]["nombre"], "Otro nombre")

    def test_revision_ruta_y_tarifa(self):
        self.editar(self.b, self.p, 8, (4,3))
        with self.assertRaisesRegex(ValueError, "cambió"):
            self.editar(self.a, self.p, 8)
        actual = self.a.paquetes()[1]
        self.b.guardar_destino("Frutillar", 28000, uid=4)
        with self.assertRaisesRegex(ValueError, "cambió"):
            self.editar(self.a, actual, 9)

    def test_migrar_v4(self):
        with closing(conectar(":memory:")) as db:
            db.executescript((SQL/"esquema.sql").read_text(encoding="utf8"))
            db.execute("PRAGMA foreign_keys=OFF")
            db.execute("PRAGMA legacy_alter_table=ON")
            for nombre in ("v3.sql", "v4.sql"):
                db.executescript((SQL/nombre).read_text(encoding="utf8"))
            db.execute("PRAGMA legacy_alter_table=OFF")
            db.execute("PRAGMA foreign_keys=ON")
            with db:
                db.execute("INSERT INTO paquete(nombre,inicio,fin,capacidad) VALUES('Sur','2099-02-01','2099-02-03',7)")
            migrar(db)
            migrar(db)
            self.assertEqual(tuple(db.execute("SELECT nombre, capacidad, length(revision) FROM paquete").fetchone()), ("Sur",7,16))
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 5)
            self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone()[0], 1)
            self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())

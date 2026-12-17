import sqlite3
import unittest
from unittest.mock import patch

from db import conectar
from demo import crear
from repositorios import Repositorio
from servicios import Servicios


class Integracion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = conectar(":memory:")
        cls.addClassCleanup(cls.original.close)
        cls.cuentas = crear(cls.original)

    def setUp(self):
        self.db = conectar(":memory:")
        self.addCleanup(self.db.close)
        self.original.backup(self.db)
        self.repo = Repositorio(self.db)
        self.s = Servicios(self.repo)

    def entrar(self, nombre):
        correo = nombre + "@viajes.invalid"
        self.s.entrar(correo, self.cuentas[correo])

    def test_rf01_datos_invalidos(self):
        for correo, clave in [("sin-arroba", "frase de ejemplo"), ("dos@@foo.cl", "frase de ejemplo"),
                              ("prueba@example.invalid", "corta")]:
            with self.subTest(correo=correo), self.assertRaises(ValueError):
                self.s.registrar("Sol", correo, clave)
            self.assertIsNone(self.repo.usuario(correo))

    def test_rf05_tope_y_duplicado(self):
        self.entrar("admin")
        for nombre, costo in [("Puerto Montt", 10**9 + 1), ("  viCUÑA ", 1), ("", 2)]:
            with self.subTest(nombre=nombre), self.assertRaises(ValueError):
                self.s.guardar_destino(nombre, costo)
        with self.assertRaises(sqlite3.IntegrityError), self.db:
            self.db.execute("UPDATE destino SET costo_clp=1000000001 WHERE id=1")

    def test_rf09_fechas_y_tramos(self):
        self.entrar("admin")
        for inicio, ids in [("2099-02-29", [1,2]), ("2099-02-28", [1,1]), ("2099-02-28", [1])]:
            with self.subTest(inicio=inicio, ids=ids), self.assertRaises(ValueError):
                self.s.guardar_paquete("Sur", inicio, "2099-03-01", 5, ids)
        self.assertEqual(len(self.s.paquetes()), 2)

    def test_rf15_reversion(self):
        self.entrar("ana")
        confirmar = self.repo.reservas.confirmar

        def fallo(*args):
            confirmar(*args)
            self.assertEqual(self.db.execute("SELECT count(*) FROM detalle").fetchone()[0], 2)
            raise RuntimeError("Interrupción simulada")

        with patch.object(self.repo.reservas, "confirmar", side_effect=fallo):
            with self.assertRaisesRegex(RuntimeError, "Interrupción simulada"):
                self.s.reservar(1, 3, 50000)
        self.assertFalse(self.db.in_transaction)
        self.assertFalse(self.s.historial())
        self.assertEqual(self.db.execute("SELECT count(*) FROM detalle").fetchone()[0], 0)
        self.assertEqual(self.s.catalogo("Elqui")[0]["libres"], 5)
        self.assertFalse(self.db.execute("PRAGMA foreign_key_check").fetchall())

    def test_rf12_capacidad_sql(self):
        self.entrar("ana")
        self.s.reservar(1, 3, 50000)
        with self.assertRaises(sqlite3.IntegrityError), self.db:
            self.db.execute("UPDATE paquete SET capacidad=2 WHERE id=1")
        self.assertEqual(self.s.catalogo("Elqui")[0]["libres"], 2)

    def test_rf12_historial_y_edicion_concurrente(self):
        self.entrar("admin")
        p = self.s.paquetes()[0]
        self.entrar("ana")
        rid = self.s.reservar(1, 3, 50000)
        self.s.cancelar(rid)
        self.entrar("admin")
        for cambio in ({"nombre":"Otro"}, {"fin":"2099-12-31"},
                       {"inicio":p["fin"]}, {"ruta":[2,1]}):
            datos = dict(p, ruta=[1,2])
            datos.update(cambio)
            with self.subTest(cambio=cambio), self.assertRaisesRegex(ValueError,"historial"):
                self.s.guardar_paquete(datos["nombre"],datos["inicio"],datos["fin"],6,datos["ruta"],1,revision=p["revision"])
        self.assertEqual(self.s.paquetes()[0]["capacidad"], 5)
        self.s.guardar_paquete(p["nombre"],p["inicio"],p["fin"],6,[1,2],1,revision=p["revision"])
        self.assertEqual(self.s.paquetes()[0]["capacidad"],6)

    def test_rf12_edicion_obsoleta(self):
        self.entrar("admin")
        p = self.s.paquetes()[0]
        self.s.archivar(1,revision=self.s.paquetes()[0]["revision"])
        with self.assertRaisesRegex(ValueError,"disponible"):
            self.s.guardar_paquete(p["nombre"],p["inicio"],p["fin"],6,[1,2],1,revision=p["revision"])

    def test_rf07_retirar_destinos(self):
        self.entrar("admin")
        nuevo = self.s.guardar_destino("Ancud", 5000)
        self.assertIn("eliminado", self.s.retirar(nuevo))
        self.assertNotIn(nuevo, [d["id"] for d in self.s.destinos()])
        self.assertIn("desactivado", self.s.retirar(1))
        destino = next(d for d in self.s.destinos() if d["id"] == 1)
        self.assertEqual(destino["activo"], 0)

    def test_rf13_borrar_paquete_sin_ventas(self):
        self.entrar("admin")
        self.assertIn("eliminado", self.s.archivar(1,revision=self.s.paquetes()[0]["revision"]))
        self.assertNotIn(1, [p["id"] for p in self.s.paquetes()])
        self.assertEqual(self.repo.paquetes.tramos(1), [])
        self.assertEqual(len(self.s.destinos()), 4)

    def test_rf13_archivar_incluso_con_cancelaciones(self):
        self.entrar("ana")
        rid = self.s.reservar(1, 1, 50000)
        self.s.cancelar(rid)
        self.entrar("admin")
        self.assertIn("archivado", self.s.archivar(1,revision=self.s.paquetes()[0]["revision"]))
        self.entrar("ana")
        self.assertFalse(self.s.catalogo("Elqui"))
        self.assertEqual(self.s.historial()[0]["estado"], "cancelada")

    def test_rf15_cambio_de_precio_informa_total(self):
        self.entrar("ana")
        with self.assertRaisesRegex(ValueError, "50000 CLP.*150000 CLP"):
            self.s.reservar(1, 3, 40000)
        self.assertFalse(self.s.historial())

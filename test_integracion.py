import sqlite3
import unittest
from contextlib import closing
from datetime import date, timedelta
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
        confirmar = self.repo.confirmar

        def fallo(*args):
            confirmar(*args)
            self.assertEqual(self.db.execute("SELECT count(*) FROM detalle").fetchone()[0], 2)
            raise RuntimeError("Interrupción simulada")

        with patch.object(self.repo, "confirmar", side_effect=fallo):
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

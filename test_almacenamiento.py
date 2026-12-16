import os
import sqlite3
import unittest
from contextlib import closing
from tempfile import TemporaryDirectory
from unittest.mock import patch

from almacenamiento import abrir_existente, instalar, preparar_archivo, ruta_base, importar_demo_anterior
from demo import crear
from repositorios import Repositorio
from servicios import Servicios


class Almacenamiento(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        entorno = patch.dict(os.environ, {"LOCALAPPDATA": tmp.name})
        entorno.start()
        self.addCleanup(entorno.stop)
        self.ruta = ruta_base()
        self.datos = ("Prueba", "prueba@example.invalid", "ejemplo temporal 789")

    def test_instalacion_unica(self):
        with self.assertRaises(ValueError):
            instalar("Ana", "invalido", "corta")
        self.assertFalse(self.ruta.exists())
        instalar(*self.datos)
        with self.assertRaises(FileExistsError):
            instalar(*self.datos)
        with closing(abrir_existente(self.ruta)) as db:
            s = Servicios(Repositorio(db))
            self.assertEqual(s.entrar(*self.datos[1:]), "administrador")
            with self.assertRaises(PermissionError):
                s.crear_administrador(*self.datos)
            with db:
                db.execute("UPDATE usuario SET activo=0")
        with self.assertRaises(ValueError):
            abrir_existente(self.ruta)

    def test_no_reiniciar_base_invalida(self):
        self.ruta.parent.mkdir()
        self.ruta.write_bytes(b"archivo invalido")
        with self.assertRaises(sqlite3.DatabaseError):
            abrir_existente(self.ruta)
        with self.assertRaises(FileExistsError):
            instalar(*self.datos)
        self.assertEqual(self.ruta.read_bytes(), b"archivo invalido")

    def test_demo_separada_y_respaldo(self):
        instalar(*self.datos)
        anterior = self.ruta.parent / "original.db"
        cuentas = preparar_archivo(anterior, crear)
        importar_demo_anterior(anterior)
        self.assertTrue(anterior.exists())
        preparar_archivo(ruta_base(True), crear, reemplazar=True)
        copia, = self.ruta.parent.glob("respaldo-*.db")
        with closing(abrir_existente(copia)) as db:
            correo = "ana@viajes.invalid"
            self.assertEqual(Servicios(Repositorio(db)).entrar(correo, cuentas[correo]), "cliente")
        with closing(abrir_existente(self.ruta)) as db:
            self.assertEqual(db.execute("SELECT count(*) FROM usuario").fetchone()[0], 1)

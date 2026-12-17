import sqlite3
import unittest
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory

from db import conectar, migrar, SQL
from demo import crear
from repositorios import Repositorio
from servicios import Servicios


class Ventas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = conectar(":memory:")
        cls.addClassCleanup(cls.base.close)
        cls.claves = crear(cls.base)

    def setUp(self):
        self.db = conectar(":memory:")
        self.addCleanup(self.db.close)
        self.base.backup(self.db)
        self.repo = Repositorio(self.db)
        self.agente = self.acceso("agente")
        self.v = self.agente.catalogo()[0]

    def acceso(self, alias):
        s = Servicios(self.repo)
        correo = alias + "@viajes.invalid"
        s.entrar(correo, self.claves[correo])
        return s

    def test_venta_sin_cuenta(self):
        a = self.agente
        correo = "sol@viajes.invalid"
        uid = a.crear_ficha("Sol", correo)
        self.assertIsNone(self.repo.usuario(correo))
        ficha = a.buscar_cliente(correo.upper())
        self.assertEqual(set(ficha.keys()), {"id","nombre","correo"})
        self.assertEqual(ficha["id"], uid)
        rid = a.vender(ficha, 3, self.v)
        self.assertEqual(a.mis_ventas()[0]["total_clp"], 150000)
        with self.assertRaises(ValueError):
            a.crear_ficha("Otro", correo)
        with self.assertRaises(ValueError):
            Servicios(self.repo).registrar("Otro", correo, "Esta frase es privada 43")
        with self.assertRaises(PermissionError):
            a.cancelar(rid, "Motivo")
        self.acceso("admin").cancelar(rid, "Cierre de ruta")
        self.assertEqual(a.catalogo()[0]["libres"], 5)

    def test_titular_y_autor(self):
        ana = self.acceso("ana")
        ana.reservar(1, 1, 50000)
        ficha = self.agente.buscar_cliente("ana@viajes.invalid")
        rid = self.agente.vender(ficha, 2, self.v)
        self.assertEqual(len(ana.historial()), 2)
        self.assertEqual(len(self.agente.mis_ventas()), 1)
        self.assertEqual(self.acceso("luis").historial(), [])
        self.assertEqual(ana.historial()[0]["creada_por"], self.repo.usuario("agente@viajes.invalid")["id"])
        ana.cancelar(rid)
        self.assertEqual(self.agente.mis_ventas()[0]["estado"], "cancelada")
        self.assertEqual(self.agente.catalogo()[0]["libres"], 4)

    def test_permisos(self):
        for alias in ("admin", "ana"):
            s = self.acceso(alias)
            for accion in (s.mis_ventas, lambda: s.buscar_cliente("ana@viajes.invalid"),
                           lambda: s.crear_ficha("Sol", "sol@viajes.invalid"),
                           lambda: s.vender({}, 1, self.v)):
                with self.assertRaises(PermissionError):
                    accion()
        for accion in (self.agente.resumen, self.agente.historial, self.agente.destinos,
                       lambda: self.agente.reservar(1, 1, 50000)):
            with self.assertRaises(PermissionError):
                accion()

    def test_ficha_inactiva_y_precio(self):
        f = self.agente.buscar_cliente("ana@viajes.invalid")
        self.acceso("admin").guardar_destino("La Serena", 40000, uid=1)
        with self.assertRaises(ValueError):
            self.agente.vender(f, 1, self.v)
        with self.db:
            self.db.execute("UPDATE usuario SET activo=0 WHERE nombre='Ana'")
        with self.assertRaises(ValueError):
            self.agente.vender(f, 1, self.agente.catalogo()[0])
        self.assertEqual(self.agente.mis_ventas(), [])

    def test_dos_agentes(self):
        with self.db:
            self.db.execute("""INSERT INTO usuario(nombre,correo,rol,sal,clave_hash)
                SELECT 'Otra','otra@viajes.invalid',rol,sal,clave_hash FROM usuario WHERE rol='agente'""")
        segunda = Servicios(self.repo)
        segunda.entrar("otra@viajes.invalid", self.claves["agente@viajes.invalid"])
        f = self.agente.buscar_cliente("ana@viajes.invalid")
        self.agente.vender(f, 5, self.v)
        with self.assertRaises(ValueError):
            segunda.vender(f, 1, self.v)
        self.assertEqual(segunda.mis_ventas(), [])

    def test_agregar_agente_a_demo_anterior(self):
        from demo import agregar_agente
        ana = self.acceso("ana")
        rid = ana.reservar(1, 1, 50000)
        with self.db:
            self.db.execute("DELETE FROM usuario WHERE rol='agente'")
        credenciales = agregar_agente(self.db)
        with self.assertRaises(ValueError):
            agregar_agente(self.db)
        correo, clave = next(iter(credenciales.items()))
        self.assertEqual(Servicios(self.repo).entrar(correo, clave), "agente")
        self.assertEqual(ana.historial()[0]["id"], rid)

    def test_migracion_v3(self):
        with TemporaryDirectory() as tmp, closing(conectar(Path(tmp)/"anterior.db")) as db:
            for archivo in ("esquema.sql", "v3.sql"):
                db.executescript((SQL/archivo).read_text(encoding="utf8"))
            db.executescript("""
                INSERT INTO usuario(nombre,correo,sal,clave_hash)
                    VALUES ('Ana','ana@example.invalid',randomblob(16),randomblob(32));
                INSERT INTO destino(nombre,costo_clp) VALUES ('A',20),('B',30);
                INSERT INTO paquete(nombre,inicio,fin,capacidad) VALUES ('Ruta','2099-01-01','2099-01-02',3);
                INSERT INTO paquete_destino VALUES (1,1,1),(1,2,2);
                UPDATE paquete SET estado='publicado';
                INSERT INTO reserva(cliente_id,paquete_id,plazas,precio_unitario_clp) VALUES (1,1,2,50);
            """)
            migrar(db)
            migrar(db)
            self.assertEqual(tuple(db.execute("SELECT cliente_id,creada_por,total_clp FROM reserva").fetchone()), (1,1,100))
            self.assertEqual(db.execute("SELECT libres FROM oferta").fetchone()[0], 1)
            self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone()[0], 1)
            self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())
            self.assertEqual(len(list(Path(tmp).glob("*.v3-*.db"))), 1)
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("DELETE FROM reserva")

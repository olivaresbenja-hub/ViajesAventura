from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import sqlite3
from tempfile import TemporaryDirectory
from pathlib import Path
from threading import Barrier
import unittest
from conexion import conectar, inicializar
from reservas import reservar, cancelar, historial

class Pruebas(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ruta = Path(tmp.name)/"prueba.db"
        self.db = db = conectar(self.ruta)
        self.addCleanup(db.close)
        inicializar(db)
        db.executescript("""
        INSERT INTO usuario(correo,clave_hash,rol) VALUES
        ('a@example.invalid','$argon2id$simulado','cliente'),
        ('b@example.invalid','$argon2id$simulado','cliente'),
        ('c@example.invalid','$argon2id$simulado','administrador');
        INSERT INTO destino(nombre,pais,costo_clp) VALUES ('La Serena','Chile',30000),('Vicuña','Chile',20000);
        INSERT INTO paquete(nombre,inicio,fin,capacidad)
        VALUES ('Elqui',date('now','+30 days'),date('now','+32 days'),3);
        INSERT INTO paquete_destino VALUES(1,1,1,30000),(1,2,2,20000);
        UPDATE paquete SET estado='publicado';
        """)

    def libres(self):
        return self.db.execute("SELECT libres FROM oferta").fetchone()[0]

    def test_persistencia(self):
        reservar(self.db,1,1,2,50000)
        with closing(conectar(self.ruta)) as otra:
            self.assertEqual(historial(otra,1)[0]["total_clp"],100000)
        self.assertEqual(self.libres(),1)

    def test_precio(self):
        self.db.execute("UPDATE destino SET costo_clp=40000")
        self.db.commit()
        with self.assertRaises(ValueError):
            reservar(self.db,1,1,1,80000)
        reservar(self.db,1,1,1,50000)

    def test_propiedad(self):
        rid = reservar(self.db,1,1,2,50000)
        self.assertFalse(historial(self.db,2))
        with self.assertRaises(ValueError):
            cancelar(self.db,2,rid)
        self.assertEqual(self.libres(),1)

    def test_cancelacion(self):
        rid = reservar(self.db,1,1,3,50000)
        cancelar(self.db,1,rid)
        self.assertEqual(self.libres(),3)
        self.assertEqual(historial(self.db,1)[0]["estado"],"cancelada")
        with self.assertRaises(ValueError):
            cancelar(self.db,1,rid)

    def test_rol(self):
        with self.assertRaises(PermissionError):
            reservar(self.db,3,1,1,50000)

    def test_concurrencia(self):
        reservar(self.db,1,1,2,50000)
        barrera = Barrier(2)
        def intento(cliente):
            with closing(conectar(self.ruta)) as otra:
                barrera.wait(timeout=5)
                try:
                    reservar(otra,cliente,1,1,50000)
                    return True
                except ValueError:
                    return False
        with ThreadPoolExecutor(2) as grupo:
            self.assertEqual(sum(grupo.map(intento,[1,2])),1)
        self.assertEqual(self.libres(),0)

    def test_restricciones(self):
        reservar(self.db,1,1,1,50000)
        for sql in ["DELETE FROM destino WHERE id=1","DELETE FROM reserva","DELETE FROM paquete",
                    "UPDATE paquete SET capacidad=1","UPDATE paquete SET estado='borrador'",
                    "UPDATE reserva SET plazas=2","UPDATE destino SET costo_clp=-1",
                    "INSERT INTO reserva(cliente_id,paquete_id,plazas,precio_unitario_clp) VALUES (2,1,3,50000)",
                    "INSERT INTO paquete(nombre,inicio,fin,capacidad) VALUES('X','2030-02-30','2030-03-01',1)"]:
            with self.subTest(sql=sql), self.assertRaises(sqlite3.IntegrityError), self.db:
                self.db.execute(sql)
        self.assertFalse(self.db.execute("PRAGMA foreign_key_check").fetchall())

    def test_publicacion(self):
        self.db.execute("UPDATE paquete SET estado='borrador'")
        self.db.execute("DELETE FROM paquete_destino WHERE orden=2")
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE paquete SET estado='publicado'")

if __name__ == "__main__":
    unittest.main()

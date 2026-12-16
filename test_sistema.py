from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import date,timedelta
from tempfile import TemporaryDirectory
from pathlib import Path
from threading import Barrier
import unittest,sqlite3
from demo import crear
from db import conectar
from repositorios import Repositorio
from servicios import Servicios

class Sistema(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.orig=conectar(":memory:")
        cls.cuentas=crear(cls.orig)
        cls.addClassCleanup(cls.orig.close)

    def setUp(self):
        t=TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.path=Path(t.name)/"datos.db"
        self.db=conectar(self.path)
        self.addCleanup(self.db.close)
        self.orig.backup(self.db)
        self.r=Repositorio(self.db)

    def acceso(self,alias,db=None):
        s=Servicios(Repositorio(db or self.db))
        correo=alias+"@viajes.invalid"
        s.entrar(correo,self.cuentas[correo])
        return s

    def test_01_elqui(self):
        a,b=self.acceso("ana"),self.acceso("luis")
        libres=lambda:a.catalogo("elqui")[0]["libres"]
        rid=a.reservar(1,3,50000)
        self.assertEqual((libres(),a.historial()[0]["total_clp"]),(2,150000))
        with self.assertRaisesRegex(ValueError,"Solo quedan 2 plazas disponibles"):
            b.reservar(1,3,50000)
        self.assertEqual((libres(),b.historial()),(2,[]))
        b.reservar(1,2,50000)
        self.assertEqual((libres(),b.historial()[0]["total_clp"]),(0,100000))
        a.cancelar(rid)
        self.assertEqual(libres(),3)
        with self.assertRaisesRegex(ValueError,"ya estaba cancelada"):
            a.cancelar(rid)
        self.assertEqual(libres(),3)

    def test_tarifa(self):
        a,m=self.acceso("ana"),self.acceso("admin")
        a.reservar(1,1,50000)
        m.guardar_destino("La Serena",40000,uid=1)
        with self.assertRaises(ValueError):
            a.reservar(1,1,50000)
        a.reservar(1,1,60000)
        with closing(conectar(self.path)) as db:
            h=self.acceso("ana",db).historial()
            self.assertEqual([r["total_clp"] for r in h],[60000,50000])
            self.assertEqual(h[1]["detalle"][0]["tarifa"],30000)
            self.assertEqual(db.execute("PRAGMA foreign_keys").fetchone()[0],1)
            self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())

    def test_permisos(self):
        a,b=self.acceso("ana"),self.acceso("luis")
        rid=a.reservar(1,1,50000)
        for op in [lambda:b.cancelar(rid),lambda:b.cancelar(rid,"agencia"),b.resumen,b.destinos]:
            with self.assertRaises(PermissionError):
                op()
        b.salir()
        with self.assertRaises(PermissionError):
            b.historial()

    def test_capacidad(self):
        a,m=self.acceso("ana"),self.acceso("admin")
        a.reservar(1,3,50000)
        p=m.paquetes()[0]
        def fijar(n):
            m.guardar_paquete(p["nombre"],p["inicio"],p["fin"],n,[1,2],1)
        with self.assertRaises(sqlite3.IntegrityError):
            fijar(2)
        fijar(3)
        self.assertEqual(a.catalogo()[0]["libres"],0)

    def test_agencia(self):
        a,m=self.acceso("ana"),self.acceso("admin")
        rid=a.reservar(1,2,50000)
        m.retirar(1)
        self.assertFalse(a.catalogo("elqui"))
        with self.assertRaises(ValueError):
            a.reservar(1,1,50000)
        m.cancelar(rid,"Cierre de ruta")
        h=a.historial()[0]
        self.assertEqual((h["motivo"],h["devolucion_clp"]),("Cierre de ruta",100000))
        self.assertEqual(m.resumen()[1:],(0,0))

    def test_bloqueo(self):
        s=Servicios(self.r,lambda:100)
        correo="ana@viajes.invalid"
        for _ in range(5):
            with self.assertRaises(PermissionError):
                s.entrar(correo,"incorrecta")
        with self.assertRaises(PermissionError):
            Servicios(self.r,lambda:399).entrar(correo,self.cuentas[correo])
        self.assertEqual(Servicios(self.r,lambda:400).entrar(correo,self.cuentas[correo]),"cliente")

    def test_registro(self):
        s=Servicios(self.r)
        clave="ejemplo prueba 123"
        for nombre in ("Sol","Mar"):
            s.registrar(nombre,nombre+"@test.invalid",clave)
        with self.assertRaises(ValueError):
            s.registrar("Sol","SOL@test.invalid",clave)
        u,v=[self.r.usuario(n+"@test.invalid") for n in ("sol","mar")]
        self.assertNotEqual(u["sal"],v["sal"])
        self.assertNotEqual(u["clave_hash"],v["clave_hash"])
        self.assertEqual(u["rol"],"cliente")

    def test_fecha(self):
        m=self.acceso("admin")
        hoy=date.today()
        with self.assertRaises(ValueError):
            m.guardar_paquete("Pasado",str(hoy-timedelta(days=1)),str(hoy),5,[1,2])
        with self.db:
            self.db.execute("UPDATE paquete SET inicio=date('now','localtime') WHERE id=1")
        with self.assertRaises(ValueError):
            self.acceso("ana").reservar(1,1,50000)

    def test_concurrencia(self):
        self.acceso("ana").reservar(1,4,50000)
        barrera=Barrier(2)
        def intento(nombre):
            with closing(conectar(self.path)) as db:
                s=self.acceso(nombre,db)
                barrera.wait(timeout=10)
                try:
                    s.reservar(1,1,50000)
                    return True
                except ValueError:
                    return False
        with ThreadPoolExecutor(2) as grupo:
            self.assertEqual(sum(grupo.map(intento,["ana","luis"])),1)

    def test_catalogo(self):
        m=self.acceso("admin")
        i=m.guardar_destino("Ancud",3000)
        dia=str(date.today()+timedelta(days=4))
        j=m.guardar_paquete("Sur",dia,dia,2,[i,3])
        m.guardar_paquete("Chiloé",dia,dia,4,[i,4],j)
        a=self.acceso("ana")
        self.assertEqual(a.catalogo("Ancud")[0]["nombre"],"Chiloé")
        m.archivar(j)
        self.assertFalse(a.catalogo("Ancud"))

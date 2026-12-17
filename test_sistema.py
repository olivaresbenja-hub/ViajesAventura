from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import date,timedelta
from tempfile import TemporaryDirectory
from pathlib import Path
from threading import Barrier
import unittest,sqlite3
from unittest.mock import patch
from demo import crear
from db import conectar, migrar, SQL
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

    def test_oferta_modificada(self):
        ana = self.acceso("ana")
        with closing(conectar(self.path)) as db:
            admin = self.acceso("admin", db)
            for cambio in ("fecha", "ruta", "nombre", "tarifas"):
                with self.subTest(cambio=cambio):
                    v = ana.catalogo()[0]
                    inicio, fin = v["inicio"], v["fin"]
                    ruta = [d["id"] for d in v["tramos"]]
                    nombre = v["nombre"]
                    if cambio == "fecha":
                        inicio = (date.fromisoformat(inicio) + timedelta(days=1)).isoformat()
                        fin = (date.fromisoformat(fin) + timedelta(days=1)).isoformat()
                    elif cambio == "ruta":
                        ruta.reverse()
                    elif cambio == "nombre":
                        nombre = "Salida alternativa"
                    else:
                        admin.guardar_destino("La Serena", 31000, uid=1)
                        admin.guardar_destino("Vicuña", 19000, uid=2)
                    admin.guardar_paquete(nombre, inicio, fin, 5, ruta, 1, revision=admin.paquetes()[0]["revision"])
                    with self.assertRaisesRegex(ValueError, "cambió"):
                        ana.reservar(1, 1, 50000, oferta=v)
                    self.assertEqual(ana.historial(), [])
                    self.assertEqual(ana.catalogo()[0]["libres"], 5)
        ana.reservar(1, 1, 50000, oferta=ana.catalogo()[0])
        self.assertEqual(len(ana.historial()), 1)

    def test_destino_reemplazado(self):
        a = self.acceso("admin")
        uid = a.guardar_destino("Atacama", 10000)
        ficha = next(d for d in a.destinos() if d["id"] == uid)
        with closing(conectar(self.path)) as db:
            b = self.acceso("admin", db)
            b.retirar(uid)
            nuevo = b.guardar_destino("Chiloé", 15000)
            self.assertEqual(uid, nuevo)
            with self.assertRaisesRegex(ValueError, "cambió"):
                a.guardar_destino("Atacama", 20000, uid=uid, anterior=ficha)
            with self.assertRaisesRegex(ValueError, "cambió"):
                a.retirar(uid, anterior=ficha)
            actual = next(d for d in a.destinos() if d["id"] == uid)
            self.assertEqual(actual["nombre"], "Chiloé")
            a.guardar_destino("Chiloé", 17000, uid=uid, anterior=actual)
            with self.assertRaisesRegex(ValueError, "cambió"):
                b.guardar_destino("Chiloé", 15000, uid=uid, anterior=actual)

    def test_correo_dominio(self):
        s = Servicios(self.r)
        for correo in ("ana@dominio..cl", "ana@-dominio.cl", "ana@dominio-.cl",
                       "ana@.cl", "ana@dominio.c1", "a..b@dominio.cl", "ana@a_b.cl"):
            with self.subTest(correo=correo), self.assertRaises(ValueError):
                s.registrar("Sol", correo, "Una frase de prueba 42")
            self.assertIsNone(self.r.usuario(correo))
        s.registrar("Sol", "Sol+1@sub.mi-agencia.cl", "Una frase de prueba 42")
        self.assertIsNotNone(self.r.usuario("sol+1@sub.mi-agencia.cl"))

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

    def test_rf01_clave_comun_no_crea_cuenta(self):
        correo = "sol@example.invalid"
        with self.assertRaisesRegex(ValueError, "común"):
            Servicios(self.r).registrar("Sol", correo, "PASSWORD1234")
        self.assertIsNone(self.r.usuario(correo))

    def test_cp34b_agencia_y_cliente_en_salida(self):
        ana, admin = self.acceso("ana"), self.acceso("admin")
        rid = ana.reservar(1, 2, 50000)
        salida = date.fromisoformat(ana.historial()[0]["inicio"])
        with patch("servicios.date", wraps=date) as fecha:
            fecha.today.return_value = salida
            with self.assertRaisesRegex(ValueError, "plazo"):
                ana.cancelar(rid)
            with self.assertRaisesRegex(ValueError, "motivo"):
                admin.cancelar(rid, " ")
            admin.cancelar(rid, " Cierre de ruta ")
            with self.assertRaisesRegex(ValueError, "ya estaba"):
                admin.cancelar(rid, "Otro motivo")
        with closing(conectar(self.path)) as db:
            fila = self.acceso("ana", db).historial()[0]
            self.assertEqual(fila["estado"], "agencia")
            self.assertEqual(fila["motivo"], "Cierre de ruta")
            self.assertEqual(fila["cancelada_por"], self.r.usuario("admin@viajes.invalid")["id"])
            self.assertIsNotNone(fila["cancelada_utc"])
            self.assertEqual(fila["devolucion_clp"], 100000)

    def test_cp35_agencia_fuera_de_plazo(self):
        ana, admin = self.acceso("ana"), self.acceso("admin")
        rid = ana.reservar(1, 1, 50000)
        salida = date.fromisoformat(ana.historial()[0]["inicio"])
        with patch("servicios.date", wraps=date) as fecha:
            fecha.today.return_value = salida + timedelta(days=1)
            with self.assertRaisesRegex(ValueError, "plazo"):
                admin.cancelar(rid, "Cierre de ruta")
        self.assertEqual(ana.historial()[0]["estado"], "confirmada")

    def test_rf17_autor_de_cancelacion(self):
        ana = self.acceso("ana")
        rid = ana.reservar(1, 1, 50000)
        ana.cancelar(rid)
        fila = ana.historial()[0]
        self.assertEqual(fila["cancelada_por"], fila["creada_por"])

    def test_migrar_v2_con_historial(self):
        ruta = self.path.with_name("anterior.db")
        with closing(conectar(ruta)) as db:
            db.executescript((SQL / "esquema.sql").read_text(encoding="utf-8"))
            db.executescript("""
                INSERT INTO usuario(nombre,correo,sal,clave_hash) VALUES
                    ('Ana','ana@example.invalid',randomblob(16),randomblob(32));
                INSERT INTO destino(nombre,costo_clp) VALUES ('Vicuña',20000),('La Serena',30000);
                INSERT INTO paquete(nombre,inicio,fin,capacidad)
                    VALUES('Elqui','2099-01-10','2099-01-12',5);
                INSERT INTO paquete_destino VALUES(1,1,1),(1,2,2);
                UPDATE paquete SET estado='publicado';
                INSERT INTO reserva(cliente_id,paquete_id,plazas,precio_unitario_clp)
                    VALUES(1,1,2,50000),(1,1,1,50000);
                UPDATE reserva SET estado='cancelada',cancelada_utc=CURRENT_TIMESTAMP WHERE id=1;
            """)
            antes = [tuple(r) for r in db.execute("SELECT * FROM detalle ORDER BY reserva_id,orden")]
            migrar(db)
        with closing(conectar(ruta)) as db:
            migrar(db)
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 5)
            self.assertFalse(db.execute("PRAGMA foreign_key_check").fetchall())
            self.assertEqual(antes, [tuple(r) for r in db.execute("SELECT * FROM detalle ORDER BY reserva_id,orden")])
            filas = db.execute("SELECT estado,total_clp,cancelada_por FROM reserva ORDER BY id")
            self.assertEqual([tuple(r) for r in filas], [("cancelada",100000,None),("confirmada",50000,None)])
            with self.assertRaises(sqlite3.IntegrityError):
                db.execute("UPDATE reserva SET estado='cancelada',cancelada_utc=CURRENT_TIMESTAMP WHERE id=2")
            self.assertNotIn("date('now'", db.execute("SELECT sql FROM sqlite_master WHERE name='solo_cancelar'").fetchone()[0])
        copias = list(ruta.parent.glob("anterior.v2-*.db"))
        self.assertEqual(len(copias),1)
        with closing(conectar(copias[0])) as copia:
            self.assertEqual(copia.execute("PRAGMA user_version").fetchone()[0],2)
            self.assertEqual(copia.execute("SELECT count(*) FROM reserva").fetchone()[0],2)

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
            m.guardar_paquete(p["nombre"],p["inicio"],p["fin"],n,[1,2],1,revision=p["revision"])
        with self.assertRaisesRegex(ValueError, "3 plazas vendidas"):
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
        m.guardar_paquete("Chiloé",dia,dia,4,[i,4],j,revision=next(x["revision"] for x in m.paquetes() if x["id"]==j))
        a=self.acceso("ana")
        self.assertEqual(a.catalogo("Ancud")[0]["nombre"],"Chiloé")
        m.archivar(j,revision=next(x["revision"] for x in m.paquetes() if x["id"]==j))
        self.assertFalse(a.catalogo("Ancud"))

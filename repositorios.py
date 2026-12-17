from contextlib import contextmanager
from datetime import date
from modelos import Reserva, Paquete, Destino

class AccesoSQL:
    def __init__(self, db):
        self.db = db

    def uno(self, sql, *args):
        return self.db.execute(sql, args).fetchone()

    def todos(self, sql, *args):
        return self.db.execute(sql, args).fetchall()

    def ejecutar(self, sql, *args):
        return self.db.execute(sql, args).lastrowid


class UsuarioRepositorio(AccesoSQL):
    def hay_usuarios(self):
        return self.uno("SELECT 1 FROM usuario LIMIT 1") is not None

    def usuario(self, correo):
        return self.uno("SELECT * FROM usuario WHERE correo=?", correo)

    def ficha(self, correo):
        return self.uno("""SELECT f.id,f.nombre,f.correo FROM ficha f
                            LEFT JOIN usuario u ON u.id=f.usuario_id
                            WHERE f.correo=? AND (f.usuario_id IS NULL OR u.activo=1)""", correo)

    def nueva_ficha(self, nombre, correo):
        return self.ejecutar("INSERT INTO ficha(nombre,correo) VALUES(?,?)", nombre, correo)

    def correo_ocupado(self, correo):
        return self.uno("SELECT 1 FROM ficha WHERE correo=? UNION SELECT 1 FROM usuario WHERE correo=?",
                        correo, correo)

    def alta(self, nombre, correo, sal, clave, rol):
        return self.ejecutar("INSERT INTO usuario(nombre,correo,sal,clave_hash,rol) VALUES(?,?,?,?,?)",
                             nombre,correo,sal,clave,rol)

    def intentos(self, uid, n, hasta):
        self.ejecutar("UPDATE usuario SET fallos=?, bloqueo=? WHERE id=?", n,hasta,uid)

    def rol(self, uid):
        return self.uno("SELECT rol FROM usuario WHERE id=? AND activo=1",uid)


class DestinoRepositorio(AccesoSQL):
    def destinos(self):
        return self.todos("SELECT * FROM destino ORDER BY nombre")

    def destino(self, uid, nombre, costo, descripcion, activo):
        if uid is None:
            return self.ejecutar("INSERT INTO destino(nombre,costo_clp,descripcion) VALUES(?,?,?)",
                                 nombre,costo,descripcion)
        self.ejecutar("UPDATE destino SET nombre=?,costo_clp=?,descripcion=?,activo=? WHERE id=?",
                       nombre,costo,descripcion,activo,uid)
        return uid

    def usos(self, uid):
        return self.uno("SELECT count(*) FROM paquete_destino WHERE destino_id=?", uid)[0]

    def retirar(self, uid, conservar):
        sql = "UPDATE destino SET activo=0 WHERE id=?" if conservar else "DELETE FROM destino WHERE id=?"
        if not self.db.execute(sql, (uid,)).rowcount:
            raise ValueError("El destino ya no existe")


class PaqueteRepositorio(AccesoSQL):
    def tramos(self, uid):
        return self.todos("""SELECT d.* FROM paquete_destino pd JOIN destino d ON d.id=pd.destino_id
                             WHERE paquete_id=? ORDER BY orden""",uid)

    def paquetes(self):
        return self.todos("""SELECT p.*,EXISTS(SELECT 1 FROM reserva WHERE paquete_id=p.id) AS con_historial,
                          coalesce((SELECT sum(plazas) FROM reserva WHERE paquete_id=p.id
                          AND estado='confirmada'),0) AS vendidas FROM paquete p ORDER BY inicio""")

    def comprobar_revision(self, uid, revision):
        actual = self.uno("SELECT revision FROM paquete WHERE id=? AND estado='publicado'", uid)
        if actual is None:
            raise ValueError("El paquete ya no está disponible. Vuelve al listado.")
        if actual["revision"] != revision:
            raise ValueError("El paquete cambió. Vuelve al listado antes de continuar.")

    def paquete(self, uid, nombre, inicio, fin, capacidad, destinos):
        args = nombre,inicio,fin,capacidad
        if uid is None:
            uid = self.ejecutar("INSERT INTO paquete(nombre,inicio,fin,capacidad) VALUES(?,?,?,?)",*args)
        else:
            actual = self.uno("SELECT nombre,inicio,fin FROM paquete WHERE id=? AND estado='publicado'",uid)
            if actual is None:
                raise ValueError("El paquete ya no está disponible. Vuelve al listado.")
            if self.contar_reservas(uid):
                if tuple(actual) != (nombre,inicio,fin) or destinos != [x["id"] for x in self.tramos(uid)]:
                    raise ValueError("El viaje ya tiene historial. Solo puedes cambiar las plazas.")
                self.ejecutar("UPDATE paquete SET capacidad=? WHERE id=?",capacidad,uid)
                return uid
            self.ejecutar("UPDATE paquete SET estado='borrador',nombre=?,inicio=?,fin=?,capacidad=? WHERE id=?",*args,uid)
            self.ejecutar("DELETE FROM paquete_destino WHERE paquete_id=?",uid)
        for orden,d in enumerate(destinos,1):
            self.ejecutar("INSERT INTO paquete_destino VALUES(?,?,?)",uid,d,orden)
        self.ejecutar("UPDATE paquete SET estado='publicado' WHERE id=?",uid)
        return uid

    def contar_reservas(self, uid):
        return self.uno("SELECT count(*) FROM reserva WHERE paquete_id=?", uid)[0]

    def vendidas(self, uid):
        return self.uno("""SELECT coalesce(sum(plazas),0) FROM reserva
                         WHERE paquete_id=? AND estado='confirmada'""", uid)[0]

    def retirar(self, uid, conservar):
        if conservar:
            self.ejecutar("UPDATE paquete SET estado='archivado' WHERE id=?", uid)
        else:
            if not self.db.execute("DELETE FROM paquete WHERE id=?", (uid,)).rowcount:
                raise ValueError("El paquete ya no existe")

    def ruta(self, ids):
        return tuple(Destino.desde_fila(self.uno("SELECT * FROM destino WHERE id=?", i))
                     for i in ids)

    def oferta(self):
        return self.todos("SELECT * FROM oferta ORDER BY inicio")

    def disponible(self, uid):
        fila = self.uno("SELECT * FROM oferta WHERE id=?", uid)
        if fila:
            ruta = tuple(Destino.desde_fila(d) for d in self.tramos(uid))
            return Paquete(fila["nombre"], date.fromisoformat(fila["inicio"]),
                           date.fromisoformat(fila["fin"]), fila["capacidad"], ruta,
                           fila["capacidad"] - fila["libres"])


class ReservaRepositorio(AccesoSQL):
    def titular(self, usuario):
        return self.uno("SELECT id FROM ficha WHERE usuario_id=?", usuario)["id"]

    def confirmar(self, cliente, paquete, plazas, precio, autor):
        return self.ejecutar("""INSERT INTO reserva(cliente_id,paquete_id,plazas,precio_unitario_clp,creada_por)
                               VALUES(?,?,?,?,?)""",cliente,paquete,plazas,precio,autor)

    def historial(self, cliente, *, agente=None):
        filas = self.todos("""SELECT r.*,p.nombre,p.inicio,p.fin,u.nombre AS titular,a.nombre AS vendedor FROM reserva r
                            JOIN paquete p ON p.id=r.paquete_id JOIN ficha u ON r.cliente_id=u.id JOIN usuario a ON a.id=r.creada_por
                            WHERE (? IS NULL OR u.usuario_id=?) AND (? IS NULL OR r.creada_por=?)
                            ORDER BY r.id DESC""", cliente,cliente,agente,agente)
        return [dict(r,detalle=self.todos("SELECT * FROM detalle WHERE reserva_id=? ORDER BY orden",r['id']))
                for r in filas]

    def buscar_reserva(self, rid, cliente):
        fila = self.uno("""SELECT r.*,p.inicio,f.usuario_id FROM reserva r JOIN paquete p ON p.id=r.paquete_id
                         JOIN ficha f ON f.id=r.cliente_id
                         WHERE r.id=? AND (? IS NULL OR f.usuario_id=?)""",rid,cliente,cliente)
        if fila:
            return Reserva(fila["id"], fila["usuario_id"], date.fromisoformat(fila["inicio"]), fila["estado"])

    def cancelar(self, rid, estado, motivo, autor):
        cambio = self.db.execute("""UPDATE reserva SET estado=?, motivo=?, cancelada_por=?,
            cancelada_utc=CURRENT_TIMESTAMP WHERE id=? AND estado='confirmada'""",
            (estado, motivo, autor, rid))
        if cambio.rowcount != 1:
            raise ValueError("Reserva no disponible")

class Repositorio:
    """Una sola conexión para toda la operación, incluso cuando intervienen varias tablas."""

    def __init__(self, db):
        self.db = db
        self.usuarios = UsuarioRepositorio(db)
        self.destinos = DestinoRepositorio(db)
        self.paquetes = PaqueteRepositorio(db)
        self.reservas = ReservaRepositorio(db)

    def usuario(self, correo):
        return self.usuarios.usuario(correo)

    def alta(self, *datos):
        return self.usuarios.alta(*datos)

    @contextmanager
    def escritura(self):
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            yield

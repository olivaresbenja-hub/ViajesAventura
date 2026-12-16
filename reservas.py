from modelos import Administrador, Cliente

def _autorizar(db, sesion_id, accion):
    fila = db.execute("SELECT rol FROM usuario WHERE activo=1 AND id=?", (sesion_id,)).fetchone()
    if not fila:
        raise PermissionError("Sin acceso")
    usuario = {"administrador": Administrador, "cliente": Cliente}[fila["rol"]](sesion_id)
    if not usuario.permite(accion):
        raise PermissionError("Sin acceso")
    return usuario

def reservar(db, sesion_id, paquete_id, plazas, precio_visto):
    if type(plazas) is not int or plazas < 1:
        raise ValueError("Cantidad inválida")
    with db:
        db.execute("BEGIN IMMEDIATE")
        cliente = _autorizar(db, sesion_id, "reservar")
        oferta = db.execute("SELECT precio_clp, libres FROM oferta WHERE id=?", (paquete_id,)).fetchone()
        if not oferta or oferta["libres"] < plazas or oferta["precio_clp"] != precio_visto:
            raise ValueError("Actualiza la disponibilidad y el precio")
        return db.execute("""INSERT INTO reserva(cliente_id,paquete_id,plazas,precio_unitario_clp)
                             VALUES(?,?,?,?)""", (cliente.id,paquete_id,plazas,oferta["precio_clp"])).lastrowid

def historial(db, sesion_id):
    cliente = _autorizar(db, sesion_id, "historial_propio")
    return db.execute("""SELECT r.*,p.nombre,p.inicio,p.fin FROM reserva r
                         JOIN paquete p ON p.id=r.paquete_id WHERE cliente_id=?
                         ORDER BY r.creada_utc DESC,r.id DESC""",(cliente.id,)).fetchall()

def cancelar(db, sesion_id, reserva_id):
    with db:
        db.execute("BEGIN IMMEDIATE")
        cliente = _autorizar(db, sesion_id, "cancelar_propia")
        cambio = db.execute("""UPDATE reserva SET estado='cancelada'
                               WHERE id=? AND cliente_id=? AND estado='confirmada'
                               AND paquete_id IN (SELECT id FROM paquete WHERE inicio>date('now','localtime'))""",
                            (reserva_id,cliente.id))
        if cambio.rowcount != 1:
            raise ValueError("Reserva no disponible para cancelar")

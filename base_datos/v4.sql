-- La migración copia los registros antes de instalar los disparadores.
ALTER TABLE usuario RENAME TO usuario_v3;
ALTER TABLE reserva RENAME TO reserva_v3;
CREATE TABLE usuario (
    id INTEGER PRIMARY KEY,
    correo TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK (correo=trim(correo) AND length(correo)>3),
    nombre TEXT NOT NULL CHECK(length(trim(nombre))>0),
    sal BLOB NOT NULL CHECK(length(sal)=16),
    clave_hash BLOB NOT NULL CHECK(length(clave_hash)=32),
    fallos INTEGER NOT NULL DEFAULT 0,
    bloqueo INTEGER NOT NULL DEFAULT 0,
    rol TEXT NOT NULL DEFAULT 'cliente' CHECK (rol IN ('cliente','administrador','agente')),
    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0,1))
) STRICT;


INSERT INTO usuario SELECT * FROM usuario_v3;
CREATE TABLE ficha (
    id INTEGER PRIMARY KEY,
    usuario_id INTEGER UNIQUE REFERENCES usuario(id) ON DELETE RESTRICT,
    nombre TEXT NOT NULL CHECK(length(trim(nombre)) BETWEEN 1 AND 80),
    correo TEXT UNIQUE NOT NULL COLLATE NOCASE
) STRICT;
INSERT INTO ficha(id,usuario_id,nombre,correo)
    SELECT id,id,nombre,correo FROM usuario WHERE rol='cliente';
CREATE TRIGGER ficha_de_cuenta AFTER INSERT ON usuario WHEN NEW.rol='cliente'
BEGIN
    INSERT INTO ficha(usuario_id,nombre,correo) VALUES(NEW.id, NEW.nombre, NEW.correo);
END;
CREATE TRIGGER ficha_sin_cuenta BEFORE INSERT ON ficha
WHEN NEW.usuario_id IS NULL AND EXISTS(SELECT 1 FROM usuario WHERE correo=NEW.correo)
BEGIN SELECT RAISE(ABORT,'Correo ocupado'); END;
CREATE TRIGGER conservar_vinculo BEFORE UPDATE OF usuario_id ON ficha
BEGIN SELECT RAISE(ABORT,'No se permite reasignar la ficha'); END;

CREATE TABLE reserva (
    id INTEGER PRIMARY KEY,
    cliente_id INTEGER NOT NULL REFERENCES ficha(id) ON DELETE RESTRICT,
    creada_por INTEGER NOT NULL REFERENCES usuario(id) ON DELETE RESTRICT,
    cancelada_por INTEGER REFERENCES usuario(id) ON DELETE RESTRICT,
    paquete_id INTEGER NOT NULL REFERENCES paquete(id) ON DELETE RESTRICT,
    plazas INTEGER NOT NULL CHECK (plazas>0),
    precio_unitario_clp INTEGER NOT NULL CHECK (precio_unitario_clp>0),
    total_clp INTEGER GENERATED ALWAYS AS (plazas*precio_unitario_clp) STORED,
    creada_utc TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    estado TEXT NOT NULL DEFAULT 'confirmada' CHECK (estado IN ('confirmada','cancelada','agencia')),
    motivo TEXT,
    cancelada_utc TEXT,
    devolucion_clp INTEGER GENERATED ALWAYS AS (CASE WHEN estado='agencia' THEN total_clp ELSE 0 END) VIRTUAL,
    CHECK(estado!='agencia' OR length(trim(coalesce(motivo,'')))>0)
) STRICT;

INSERT INTO reserva(id,cliente_id,creada_por,paquete_id,plazas,precio_unitario_clp,
                    creada_utc,estado,motivo,cancelada_utc,cancelada_por)
SELECT id,cliente_id,cliente_id,paquete_id,plazas,precio_unitario_clp,
       creada_utc,estado,motivo,cancelada_utc,cancelada_por FROM reserva_v3;
DROP TABLE reserva_v3;
DROP TABLE usuario_v3;
CREATE INDEX ventas_agente ON reserva(creada_por,creada_utc);
CREATE TRIGGER guardar_detalle AFTER INSERT ON reserva
BEGIN
 INSERT INTO detalle SELECT NEW.id,pd.orden,d.nombre,d.costo_clp
 FROM paquete_destino pd JOIN destino d ON d.id=pd.destino_id WHERE pd.paquete_id=NEW.paquete_id;
END;
CREATE INDEX historial ON reserva(cliente_id,creada_utc);
CREATE INDEX ocupacion ON reserva(paquete_id,estado);

CREATE TRIGGER validar_reserva BEFORE INSERT ON reserva
BEGIN
    SELECT CASE WHEN NEW.estado<>'confirmada' OR NOT EXISTS
      (SELECT 1 FROM ficha f JOIN usuario u ON u.id=NEW.creada_por
       WHERE f.id=NEW.cliente_id AND u.activo=1
       AND (u.rol='agente' OR (u.rol='cliente' AND f.usuario_id=u.id))
       AND (f.usuario_id IS NULL OR EXISTS(
          SELECT 1 FROM usuario c WHERE c.id=f.usuario_id AND c.activo=1 AND c.rol='cliente')))
      THEN RAISE(ABORT,'Cliente o estado inválido') END;
    SELECT CASE WHEN NOT EXISTS (SELECT 1 FROM oferta WHERE id=NEW.paquete_id
        AND libres>=NEW.plazas AND precio_clp=NEW.precio_unitario_clp)
      THEN RAISE(ABORT,'Revisar disponibilidad o precio') END;
END;
CREATE TRIGGER conservar_historial BEFORE DELETE ON reserva
BEGIN SELECT RAISE(ABORT,'Cancelar en lugar de borrar'); END;
CREATE TRIGGER solo_cancelar BEFORE UPDATE ON reserva
WHEN OLD.estado <> 'confirmada' OR NEW.estado NOT IN ('cancelada','agencia')
 OR NEW.cancelada_utc IS NULL OR NEW.cancelada_por IS NULL
 OR NEW.creada_por<>OLD.creada_por OR NEW.id<>OLD.id OR NEW.paquete_id<>OLD.paquete_id OR NEW.cliente_id<>OLD.cliente_id
 OR NEW.plazas<>OLD.plazas OR NEW.precio_unitario_clp<>OLD.precio_unitario_clp
 OR NEW.creada_utc<>OLD.creada_utc
 OR NOT EXISTS (
    SELECT 1 FROM usuario WHERE id=NEW.cancelada_por AND activo=1 AND (
        (NEW.estado='agencia' AND rol='administrador')
        OR (NEW.estado='cancelada' AND rol='cliente' AND id=(SELECT usuario_id FROM ficha WHERE id=OLD.cliente_id))
    )
 )
BEGIN SELECT RAISE(ABORT,'Cancelación no válida'); END;
CREATE TRIGGER reserva_sin_cancelacion BEFORE INSERT ON reserva
WHEN NEW.cancelada_por IS NOT NULL OR NEW.cancelada_utc IS NOT NULL OR NEW.motivo IS NOT NULL
BEGIN SELECT RAISE(ABORT,'La reserva debe crearse confirmada'); END;
PRAGMA user_version=4;

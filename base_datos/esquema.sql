-- Versión 1. Ejecutar una vez sobre una base vacía, con SQLite >= 3.37.
PRAGMA foreign_keys = ON;
BEGIN IMMEDIATE;
CREATE TABLE usuario (
    id INTEGER PRIMARY KEY,
    correo TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK (correo=trim(correo) AND length(correo)>3),
    nombre TEXT NOT NULL CHECK(length(trim(nombre))>0),
    sal BLOB NOT NULL CHECK(length(sal)=16),
    clave_hash BLOB NOT NULL CHECK(length(clave_hash)=32),
    fallos INTEGER NOT NULL DEFAULT 0,
    bloqueo INTEGER NOT NULL DEFAULT 0,
    rol TEXT NOT NULL DEFAULT 'cliente' CHECK (rol IN ('cliente','administrador')),
    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0,1))
) STRICT;

CREATE TABLE destino (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL COLLATE NOCASE CHECK (length(trim(nombre))>0 AND nombre=trim(nombre)),
    pais TEXT NOT NULL COLLATE NOCASE DEFAULT 'Chile' CHECK(pais='Chile') CHECK (length(trim(pais))>0 AND pais=trim(pais)),
    descripcion TEXT NOT NULL DEFAULT '',
    costo_clp INTEGER NOT NULL CHECK (costo_clp BETWEEN 1 AND 1000000000),
    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0,1)),
    UNIQUE(nombre,pais)
) STRICT;

CREATE TABLE paquete (
    id INTEGER PRIMARY KEY,
    nombre TEXT NOT NULL CHECK (length(trim(nombre))>0),
    inicio TEXT NOT NULL CHECK (length(inicio)=10 AND date(inicio,'+0 days') IS inicio),
    fin TEXT NOT NULL CHECK (length(fin)=10 AND date(fin,'+0 days') IS fin AND fin>=inicio),
    capacidad INTEGER NOT NULL CHECK (capacidad BETWEEN 1 AND 10000),
    estado TEXT NOT NULL DEFAULT 'borrador' CHECK (estado IN ('borrador','publicado','archivado'))
) STRICT;

CREATE TABLE paquete_destino (
    paquete_id INTEGER NOT NULL REFERENCES paquete(id) ON DELETE CASCADE,
    destino_id INTEGER NOT NULL REFERENCES destino(id) ON DELETE RESTRICT,
    orden INTEGER NOT NULL CHECK (orden BETWEEN 1 AND 100),
    PRIMARY KEY (paquete_id,destino_id),
    UNIQUE(paquete_id,orden)
) STRICT;
CREATE INDEX por_destino ON paquete_destino(destino_id);

CREATE TABLE reserva (
    id INTEGER PRIMARY KEY,
    cliente_id INTEGER NOT NULL REFERENCES usuario(id) ON DELETE RESTRICT,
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
CREATE TABLE detalle (
    reserva_id INTEGER NOT NULL REFERENCES reserva(id),
    orden INTEGER NOT NULL,
    destino TEXT NOT NULL,
    tarifa INTEGER NOT NULL,
    PRIMARY KEY(reserva_id,orden)
) STRICT;
CREATE TRIGGER guardar_detalle AFTER INSERT ON reserva
BEGIN
 INSERT INTO detalle SELECT NEW.id,pd.orden,d.nombre,d.costo_clp
 FROM paquete_destino pd JOIN destino d ON d.id=pd.destino_id WHERE pd.paquete_id=NEW.paquete_id;
END;
CREATE INDEX historial ON reserva(cliente_id,creada_utc);
CREATE INDEX ocupacion ON reserva(paquete_id,estado);

-- Se calculan por separado para no multiplicar las plazas por el número de destinos.
CREATE VIEW oferta AS
SELECT p.*,
    (SELECT SUM(d.costo_clp) FROM paquete_destino pd JOIN destino d ON d.id=pd.destino_id WHERE pd.paquete_id=p.id) AS precio_clp,
    p.capacidad-COALESCE((SELECT SUM(r.plazas) FROM reserva r
        WHERE r.paquete_id=p.id AND r.estado='confirmada'),0) AS libres
FROM paquete p
WHERE p.estado='publicado' AND p.inicio>date('now','localtime')
AND NOT EXISTS (SELECT 1 FROM paquete_destino pd JOIN destino d ON d.id=pd.destino_id
                WHERE pd.paquete_id=p.id AND d.activo=0);

CREATE TRIGGER nuevo_paquete BEFORE INSERT ON paquete
WHEN NEW.estado<>'borrador'
BEGIN SELECT RAISE(ABORT,'Crear primero un borrador'); END;

CREATE TRIGGER publicar BEFORE UPDATE OF estado ON paquete
WHEN NEW.estado='publicado' AND
 (NEW.inicio<=date('now','localtime') OR
 (SELECT count(*) FROM paquete_destino WHERE paquete_id=OLD.id)<2 OR
 EXISTS (SELECT 1 FROM paquete_destino pd JOIN destino d ON d.id=pd.destino_id
         WHERE pd.paquete_id=OLD.id AND d.activo=0))
BEGIN SELECT RAISE(ABORT,'Revisar fecha y destinos activos'); END;

CREATE TRIGGER proteger_paquete BEFORE UPDATE ON paquete
WHEN EXISTS (SELECT 1 FROM reserva WHERE paquete_id=OLD.id) AND
 (NEW.estado='borrador' OR NEW.nombre<>OLD.nombre OR NEW.inicio<>OLD.inicio OR
  NEW.fin<>OLD.fin OR NEW.capacidad<(SELECT coalesce(sum(plazas),0) FROM reserva WHERE paquete_id=OLD.id AND estado='confirmada'))
BEGIN SELECT RAISE(ABORT,'Crear otro paquete para cambiar las condiciones'); END;

CREATE TRIGGER agregar_tramo BEFORE INSERT ON paquete_destino
WHEN (SELECT estado FROM paquete WHERE id=NEW.paquete_id)<>'borrador'
 OR NOT EXISTS (SELECT 1 FROM destino WHERE id=NEW.destino_id AND activo=1)
BEGIN SELECT RAISE(ABORT,'Se requiere borrador y tarifa vigente'); END;
CREATE TRIGGER modificar_tramo BEFORE UPDATE ON paquete_destino
BEGIN SELECT RAISE(ABORT,'Reemplazar el tramo en borrador'); END;
CREATE TRIGGER quitar_tramo BEFORE DELETE ON paquete_destino
WHEN (SELECT estado FROM paquete WHERE id=OLD.paquete_id)<>'borrador'
BEGIN SELECT RAISE(ABORT,'Itinerario cerrado'); END;

CREATE TRIGGER validar_reserva BEFORE INSERT ON reserva
BEGIN
    SELECT CASE WHEN NEW.estado<>'confirmada' OR NOT EXISTS
      (SELECT 1 FROM usuario WHERE id=NEW.cliente_id AND activo=1 AND rol='cliente')
      THEN RAISE(ABORT,'Cliente o estado inválido') END;
    SELECT CASE WHEN NOT EXISTS (SELECT 1 FROM oferta WHERE id=NEW.paquete_id
        AND libres>=NEW.plazas AND precio_clp=NEW.precio_unitario_clp)
      THEN RAISE(ABORT,'Revisar disponibilidad o precio') END;
END;
CREATE TRIGGER solo_cancelar BEFORE UPDATE ON reserva
WHEN OLD.estado<>'confirmada' OR NEW.estado NOT IN ('cancelada','agencia') OR NEW.cancelada_utc IS NULL
 OR NEW.id<>OLD.id OR NEW.paquete_id<>OLD.paquete_id OR NEW.cliente_id<>OLD.cliente_id
 OR NEW.plazas<>OLD.plazas OR NEW.precio_unitario_clp<>OLD.precio_unitario_clp
 OR NEW.creada_utc<>OLD.creada_utc OR
 (SELECT inicio FROM paquete WHERE id=OLD.paquete_id)<=date('now','localtime')
BEGIN SELECT RAISE(ABORT,'Solo se permite cancelar antes de la salida'); END;
CREATE TRIGGER conservar_historial BEFORE DELETE ON reserva
BEGIN SELECT RAISE(ABORT,'Cancelar en lugar de borrar'); END;
PRAGMA user_version=2;
COMMIT;

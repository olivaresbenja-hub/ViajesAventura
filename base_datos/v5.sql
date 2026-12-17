-- La revisión cambia aunque se reutilice un identificador tras una baja.
ALTER TABLE paquete ADD COLUMN revision BLOB NOT NULL DEFAULT X'' CHECK(length(revision) IN (0,16));
UPDATE paquete SET revision=randomblob(16);
CREATE TRIGGER revision_al_crear AFTER INSERT ON paquete
BEGIN
    UPDATE paquete SET revision=randomblob(16) WHERE id=NEW.id;
END;
CREATE TRIGGER revision_al_editar AFTER UPDATE OF nombre,inicio,fin,capacidad,estado ON paquete
BEGIN
    UPDATE paquete SET revision=randomblob(16) WHERE id=NEW.id;
END;
-- Las modificaciones de ruta pasan por borrador y publicación.
CREATE TRIGGER revision_de_destino AFTER UPDATE OF nombre,costo_clp,activo ON destino
BEGIN
    UPDATE paquete SET revision=randomblob(16)
    WHERE id IN (SELECT paquete_id FROM paquete_destino WHERE destino_id=NEW.id);
END;
PRAGMA user_version=5;

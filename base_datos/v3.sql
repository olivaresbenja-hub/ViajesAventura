ALTER TABLE reserva ADD COLUMN cancelada_por INTEGER REFERENCES usuario(id) ON DELETE RESTRICT;
DROP TRIGGER solo_cancelar;
CREATE TRIGGER solo_cancelar BEFORE UPDATE ON reserva
WHEN OLD.estado <> 'confirmada' OR NEW.estado NOT IN ('cancelada','agencia')
 OR NEW.cancelada_utc IS NULL OR NEW.cancelada_por IS NULL
 OR NEW.id<>OLD.id OR NEW.paquete_id<>OLD.paquete_id OR NEW.cliente_id<>OLD.cliente_id
 OR NEW.plazas<>OLD.plazas OR NEW.precio_unitario_clp<>OLD.precio_unitario_clp
 OR NEW.creada_utc<>OLD.creada_utc
 OR NOT EXISTS (
    SELECT 1 FROM usuario WHERE id=NEW.cancelada_por AND activo=1 AND (
        (NEW.estado='agencia' AND rol='administrador')
        OR (NEW.estado='cancelada' AND rol='cliente' AND id=OLD.cliente_id)
    )
 )
BEGIN SELECT RAISE(ABORT,'Cancelación no válida'); END;
CREATE TRIGGER reserva_sin_cancelacion BEFORE INSERT ON reserva
WHEN NEW.cancelada_por IS NOT NULL OR NEW.cancelada_utc IS NOT NULL OR NEW.motivo IS NOT NULL
BEGIN SELECT RAISE(ABORT,'La reserva debe crearse confirmada'); END;
PRAGMA user_version=3;

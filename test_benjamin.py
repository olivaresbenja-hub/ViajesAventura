import unittest
from datetime import date, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from db import conectar
from demo import crear
from repositorios import Repositorio
from servicios import Servicios
import reglas_benjamin as reglas

SALIDA = date(2027, 1, 10)
MOTIVO = "Cierre de ruta"


class CancelacionAgencia(unittest.TestCase):
    def test_cp34a_dia_anterior(self):
        self.assertTrue(reglas.validar_cancelacion_agencia("confirmada", date(2027, 1, 9), SALIDA, MOTIVO))

    def test_cp34b_mismo_dia(self):
        self.assertTrue(reglas.validar_cancelacion_agencia("confirmada", SALIDA, SALIDA, MOTIVO))
        # El cliente sigue sin poder cancelar el día de salida.
        with self.assertRaisesRegex(ValueError, "plazo"):
            reglas.validar_cancelacion("confirmada", SALIDA, SALIDA)

    def test_cp35_dia_posterior(self):
        with self.assertRaisesRegex(ValueError, "plazo"):
            reglas.validar_cancelacion_agencia("confirmada", date(2027, 1, 11), SALIDA, MOTIVO)

    def test_cp36_sin_motivo(self):
        for motivo in (None, "", "   "):
            with self.subTest(motivo=motivo):
                with self.assertRaisesRegex(ValueError, "motivo"):
                    reglas.validar_cancelacion_agencia("confirmada", SALIDA, SALIDA, motivo)

    def test_doble_cancelacion(self):
        for estado in ("cancelada", "agencia"):
            with self.subTest(estado=estado):
                with self.assertRaisesRegex(ValueError, "Esta reserva ya estaba cancelada"):
                    reglas.validar_cancelacion_agencia(estado, date(2027, 1, 9), SALIDA, MOTIVO)

    def test_estado_invalido(self):
        with self.assertRaisesRegex(ValueError, "Solo se pueden cancelar reservas confirmadas"):
            reglas.validar_cancelacion_agencia("pendiente", date(2027, 1, 9), SALIDA, MOTIVO)

    def test_fecha_tipo_incorrecto(self):
        for hoy in ("2027-01-09", datetime(2027, 1, 9, 12, 0)):
            with self.subTest(hoy=hoy):
                with self.assertRaises(TypeError):
                    reglas.validar_cancelacion_agencia("confirmada", hoy, SALIDA, MOTIVO)


class Contrasena(unittest.TestCase):
    def test_limites_longitud(self):
        for largo, valida in ((11, False), (12, True), (128, True), (129, False)):
            clave = ("viaje" + "x" * largo)[:largo]
            with self.subTest(largo=largo):
                if valida:
                    self.assertTrue(reglas.validar_contrasena(clave))
                else:
                    with self.assertRaisesRegex(ValueError, "12 a 128"):
                        reglas.validar_contrasena(clave)

    def test_solo_espacios(self):
        with self.assertRaisesRegex(ValueError, "espacios"):
            reglas.validar_contrasena(" " * 14)

    def test_contrasena_comun(self):
        for clave in ("123456789012", "Contrasena123", "CONTRASENA123"):
            with self.subTest(largo=len(clave)):
                with self.assertRaisesRegex(ValueError, "común") as ctx:
                    reglas.validar_contrasena(clave)
                self.assertNotIn(clave, str(ctx.exception))

    def test_frase_con_espacios(self):
        self.assertTrue(reglas.validar_contrasena("rio claro bajo la luna"))

    def test_tipo_incorrecto(self):
        for valor in (None, 123456789012, b"bytes-de-prueba"):
            with self.subTest(valor=valor):
                with self.assertRaises(TypeError):
                    reglas.validar_contrasena(valor)


class SeguridadBenjamin(unittest.TestCase):
    def setUp(self):
        carpeta = TemporaryDirectory()
        self.addCleanup(carpeta.cleanup)
        self.ruta = Path(carpeta.name) / "prueba.db"
        self.db = conectar(self.ruta)
        self.addCleanup(self.db.close)
        self.cuentas = crear(self.db)
        self.ahora = 100
        self.s = Servicios(Repositorio(self.db), reloj=lambda: self.ahora)
        self.correo = "ana@viajes.invalid"

    def fallar(self, servicio, veces):
        for _ in range(veces):
            with self.assertRaises(PermissionError):
                servicio.entrar(self.correo, "clave-incorrecta")

    def test_rf02_bloqueo_reapertura(self):
        self.fallar(self.s, 5)
        self.db.close()
        otra = conectar(self.ruta)
        self.addCleanup(otra.close)
        s2 = Servicios(Repositorio(otra), reloj=lambda: self.ahora)
        self.ahora = 399
        with self.assertRaises(PermissionError):
            s2.entrar(self.correo, self.cuentas[self.correo])
        self.ahora = 400
        self.assertEqual(s2.entrar(self.correo, self.cuentas[self.correo]), "cliente")

    def test_rf02_reinicio_fallos(self):
        self.fallar(self.s, 4)
        self.assertEqual(self.s.entrar(self.correo, self.cuentas[self.correo]), "cliente")
        self.s.salir()
        self.fallar(self.s, 1)
        self.assertEqual(self.s.entrar(self.correo, self.cuentas[self.correo]), "cliente")

    def test_rf04_admin_no_reserva(self):
        admin = "admin@viajes.invalid"
        self.assertEqual(self.s.entrar(admin, self.cuentas[admin]), "administrador")
        with self.assertRaises(PermissionError):
            self.s.reservar(1, 1, 50000)
        filas, plazas, total = self.s.resumen()
        self.assertEqual((len(filas), plazas, total), (0, 0, 0))

    def test_rnf02_cuenta_desactivada(self):
        self.s.entrar(self.correo, self.cuentas[self.correo])
        self.assertEqual(self.s.historial(), [])
        with self.db:
            self.db.execute("UPDATE usuario SET activo=0 WHERE correo=?", (self.correo,))
        with self.assertRaises(PermissionError):
            self.s.historial()
        with self.assertRaises(PermissionError):
            self.s.entrar(self.correo, self.cuentas[self.correo])


if __name__ == "__main__":
    unittest.main()

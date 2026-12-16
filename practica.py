from datetime import date
import unittest
from reglas_benjamin import validar_cupos, validar_cancelacion

class Practica(unittest.TestCase):
    def test_justo(self):
        self.assertIs(validar_cupos(2,2),True)

    def test_exceso(self):
        with self.assertRaisesRegex(ValueError,"Solo quedan 2 plazas disponibles"):
            validar_cupos(3,2)

    def test_agotado(self):
        with self.assertRaisesRegex(ValueError, r"^No quedan plazas disponibles \(0 cupos libres\)$"):
            validar_cupos(1,0)

    def test_una_plaza(self):
        with self.assertRaisesRegex(ValueError, "^Solo queda 1 plaza disponible$"):
            validar_cupos(2, 1)

    def test_solicitud_cero(self):
        with self.assertRaises(ValueError):
            validar_cupos(0, 5)

    def test_cantidad_booleana(self):
        with self.assertRaises(TypeError):
            validar_cupos(True, 5)

    def test_pendiente(self):
        with self.assertRaisesRegex(ValueError, "^Solo se pueden cancelar reservas confirmadas$"):
            validar_cancelacion("pendiente", date(2027, 1, 9), date(2027, 1, 10))

    def test_despues(self):
        with self.assertRaises(ValueError):
            validar_cancelacion("confirmada", date(2027, 1, 11), date(2027, 1, 10))

    def test_anterior(self):
        self.assertIs(validar_cancelacion("confirmada",date(2027,1,9),date(2027,1,10)),True)

    def test_mismo_dia(self):
        with self.assertRaises(ValueError):
            validar_cancelacion("confirmada",date(2027,1,10),date(2027,1,10))

    def test_doble(self):
        for estado in ("cancelada","agencia"):
            with self.assertRaisesRegex(ValueError,"Esta reserva ya estaba cancelada"):
                validar_cancelacion(estado,date(2027,1,9),date(2027,1,10))

if __name__=="__main__":
    unittest.main(verbosity=2)

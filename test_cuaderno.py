import unittest
from datetime import date, timedelta
from cuaderno import ocupacion, rango, semana, tema_local


class Calendario(unittest.TestCase):
    def setUp(self):
        self.salida = date(2027, 1, 10)

    def test_hora_local(self):
        self.assertEqual([tema_local(h) for h in (6,7,18,19)], ["Noche","Dia","Dia","Noche"])

    def test_elqui(self):
        a = self.salida
        self.assertEqual(semana(a,a+timedelta(2))[2], a)
        self.assertEqual(a.weekday(), 6)

    def test_fin_de_anio(self):
        a, b = date(2026,12,31), date(2027,1,2)
        self.assertEqual(rango(a,b), "31 dic 2026 – 2 ene 2027")
        self.assertIn(b, semana(a,b))

    def test_largo(self):
        a = self.salida
        b = a+timedelta(20)
        dias = semana(a,b)
        self.assertEqual((dias[0],dias[3],dias[-1]), (a,None,b))

    def test_posicion_por_fecha(self):
        a = self.salida
        self.assertEqual(ocupacion(a+timedelta(7),a+timedelta(9),a), (7,3))
        self.assertEqual(ocupacion(a,a,a), (0,1))

    def test_recorte(self):
        a = self.salida
        self.assertEqual(ocupacion(a-timedelta(2),a+timedelta(20),a), (0,14))
        self.assertIsNone(ocupacion(a,a+timedelta(2),a+timedelta(3)))

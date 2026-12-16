import test_reservas
from reservas import reservar, historial, cancelar
import unittest

class ValleDelElqui(unittest.TestCase):
    setUp = test_reservas.Pruebas.setUp
    libres = test_reservas.Pruebas.libres

    def test_valle_del_elqui(self):
        with self.db:
            self.db.execute("UPDATE paquete SET nombre='Valle del Elqui', capacidad=5")
        ana = reservar(self.db,1,1,3,50000)
        self.assertEqual(historial(self.db,1)[0]['total_clp'],150000)
        self.assertEqual(self.libres(),2)
        with self.assertRaises(ValueError):
            reservar(self.db,2,1,3,50000)
        self.assertFalse(historial(self.db,2))
        self.assertEqual(self.libres(),2)
        reservar(self.db,2,1,2,50000)
        self.assertEqual(historial(self.db,2)[0]['total_clp'],100000)
        self.assertEqual(self.libres(),0)
        cancelar(self.db,1,ana)
        self.assertEqual(self.libres(),3)
        with self.assertRaises(ValueError):
            cancelar(self.db,1,ana)
        self.assertEqual(self.libres(),3)


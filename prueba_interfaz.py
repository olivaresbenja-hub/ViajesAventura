"""Ejecutar con python -B -m unittest prueba_interfaz en un escritorio con Tk."""
import unittest
import tkinter as tk

from db import conectar
from demo import crear
from repositorios import Repositorio
from servicios import Servicios
from ui import Aplicacion, ventana


def controles(padre):
    for hijo in padre.winfo_children():
        yield hijo
        yield from controles(hijo)


class ReservaVisual(unittest.TestCase):
    def test_total_y_cupos(self):
        db = conectar(":memory:")
        self.addCleanup(db.close)
        cuentas = crear(db)
        servicio = Servicios(Repositorio(db))
        raiz = ventana()
        self.addCleanup(raiz.destroy)
        app = Aplicacion(raiz, servicio)
        correo = "ana@viajes.invalid"
        app.rol = servicio.entrar(correo, cuentas[correo])
        app.catalogo()
        raiz.update()
        viaje = servicio.catalogo()[0]
        observados = []

        def comprobar():
            modal = raiz.grab_current()
            try:
                botones = {w["text"]: w for w in controles(modal) if isinstance(w, tk.Button)}
                campo = next(w for w in controles(modal) if isinstance(w, tk.Entry))
                campo.delete(0, tk.END)
                campo.insert(0, "6")
                observados.append(str(botones["Confirmar reserva"]["state"]))
                campo.delete(0, tk.END)
                campo.insert(0, "1")
                for _ in range(2):
                    botones["+"].invoke()
                    observados.append(next(w["text"] for w in controles(modal)
                                           if isinstance(w, tk.Label) and w["text"].startswith("Total")))
                botones["Confirmar reserva"].invoke()
            finally:
                if modal and modal.winfo_exists():
                    modal.destroy()

        raiz.after(150, comprobar)
        app.reservar(viaje)
        self.assertEqual(observados, ["disabled", "Total   $100.000", "Total   $150.000"])
        self.assertEqual(servicio.catalogo()[0]["libres"], 2)
        self.assertEqual(servicio.historial()[0]["total_clp"], 150000)

"""Ejecutar con python -B -m unittest prueba_interfaz en un escritorio con Tk."""
import unittest
from unittest.mock import patch
import tkinter as tk
from tkinter import ttk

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
    def cerrar_ventana(self):
        for tarea in self.raiz.tk.call("after","info"):
            self.raiz.after_cancel(tarea)
        self.raiz.destroy()

    def setUp(self):
        db = conectar(":memory:")
        self.addCleanup(db.close)
        self.cuentas = crear(db)
        self.s = Servicios(Repositorio(db))
        self.raiz = ventana()
        self.raiz.withdraw()
        self.addCleanup(self.cerrar_ventana)
        self.app = Aplicacion(self.raiz, self.s)
        self.entrar("ana")

    def entrar(self, alias):
        self.s.salir()
        correo = alias + "@viajes.invalid"
        self.app.rol = self.s.entrar(correo, self.cuentas[correo])

    def pulsar(self, nombre):
        next(w for w in controles(self.raiz)
             if isinstance(w, tk.Button) and w["text"] == nombre).invoke()
        self.raiz.update()

    def test_itinerario_editable_y_bloqueado(self):
        self.s.cancelar(self.s.reservar(1, 1, 50000))
        self.entrar("admin")
        bloqueado, editable = self.s.paquetes()
        self.app.editar_paquete(bloqueado)
        self.assertFalse(any(isinstance(w, ttk.Combobox) for w in controles(self.raiz)))
        campos=[w for w in controles(self.raiz) if isinstance(w,tk.Entry)]
        self.assertEqual([w["state"] for w in campos],["readonly"]*3+["normal"])
        campos[-1].delete(0,tk.END)
        campos[-1].insert(0,"6")
        self.pulsar("Guardar cambios")
        self.assertEqual(self.s.paquetes()[0]["capacidad"],6)
        self.app.editar_paquete(editable)
        self.pulsar("Quitar")
        combo = next(w for w in controles(self.raiz) if isinstance(w, ttk.Combobox))
        combo.set("Puerto Varas")
        combo.event_generate("<<ComboboxSelected>>")
        self.pulsar("Guardar cambios")
        self.assertEqual([d["nombre"] for d in self.s.paquetes()[1]["tramos"]],
                         ["Frutillar", "Puerto Varas"])

    def test_proxima_y_desglose(self):
        self.s.reservar(1, 3, 50000)
        self.s.reservar(2, 1, 70000)
        self.app.historial()
        self.pulsar("Ver detalle")
        textos = [w["text"] for w in controles(self.raiz) if isinstance(w, tk.Label)]
        for valor in ("Valle del Elqui", "3 × $30.000", "3 × $20.000", "$150.000"):
            self.assertIn(valor, textos)
        self.pulsar("←  Mis reservas")

    def test_total_y_cupos(self):
        app, servicio, raiz = self.app, self.s, self.raiz
        app.catalogo()
        raiz.update()
        viaje = servicio.catalogo()[0]
        observados = []

        def comprobar():
            modal = next(w for w in controles(raiz) if isinstance(w,tk.Toplevel))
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
        # El diálogo se construye sin capturar foco, teclado ni ratón del escritorio.
        with patch.object(tk.Toplevel,"deiconify"), patch.object(tk.Toplevel,"grab_set"):
            app.reservar(viaje)
        self.assertEqual(observados, ["disabled", "Total   $100.000", "Total   $150.000"])
        self.assertEqual(servicio.catalogo()[0]["libres"], 2)
        self.assertEqual(servicio.historial()[0]["total_clp"], 150000)

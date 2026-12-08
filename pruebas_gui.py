"""Prueba de integración de las dos modalidades en una pantalla Tk real."""
import unittest
from time import monotonic, sleep
from types import SimpleNamespace
from unittest.mock import patch
from interfaz import Aplicacion
from juego import Juego


class IntegracionGrafica(unittest.TestCase):
    """Ejercita botones, privacidad, turnos y contadores sin audio."""

    def setUp(self):
        self.app = Aplicacion()
        self.app.sonido.set(False)
        self.app.animar.set(False)
        self.app.update()

    def tearDown(self):
        self.app.destroy()

    def partida(self, local):
        """Abre una partida reproducible y procesa su distribución gráfica."""
        with patch("interfaz.Juego", side_effect=lambda **kw: Juego(1, **kw)):
            self.app.nueva_partida(local)
        self.app.update()
        self.assertEqual(self.app.juego.fase, "robar")

    def descartar(self):
        """Pulsa sobre una carta real del lienzo."""
        x, y, x2, y2 = self.app.zonas[0]
        self.app.clic(SimpleNamespace(x=(x+x2)/2, y=(y+y2)/2))
        self.app.update()

    def test_dos_jugadores_gui(self):
        self.partida(True)
        app = self.app
        self.assertTrue(app.privacidad)
        self.assertEqual(str(app.boton_mazo["state"]), "disabled")
        app.boton_revelar.invoke()
        self.assertFalse(app.privacidad)
        app.boton_mazo.invoke()
        self.assertEqual(len(app.juego.mano_activa), 8)
        self.descartar()
        self.assertEqual(app.juego.activo, "cpu")
        self.assertTrue(app.privacidad)
        self.assertEqual(str(app.boton_mazo["state"]), "disabled")
        app.boton_revelar.invoke()
        app.boton_descarte.invoke()
        self.assertEqual(app.juego.ultimo_cpu["comparaciones"], 28)
        self.descartar()
        self.assertEqual(app.juego.activo, "humano")
        self.assertTrue(app.privacidad)
        self.assertEqual(len(app.juego.mano_humano), 7)
        self.assertEqual(len(app.juego.mano_cpu), 7)

    def test_cpu_gui(self):
        self.partida(False)
        app = self.app
        app.boton_mazo.invoke()
        self.assertEqual(app.juego.fase, "descartar")
        self.descartar()
        limite = monotonic()+4
        while app.juego.fase == "cpu" and monotonic() < limite:
            app.update()
            sleep(.02)
        self.assertEqual(app.juego.fase, "robar")
        self.assertEqual(app.juego.ultimo_cpu["comparaciones"], 28)
        self.assertEqual(app.juego.turno, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)

"""Pruebas reproducibles del núcleo y las reglas."""
import unittest
from random import Random
from algoritmos import *
from cartas import *
from juego import Juego


class PruebasAlgoritmos(unittest.TestCase):
    def verificar(self, datos):
        for metodo in (insertion_sort, selection_sort):
            with self.subTest(metodo=metodo.__name__):
                copia, cont = datos.copy(), crear_contador()
                metodo(copia, cont)
                self.assertEqual(copia, sorted(datos))

    def test_vacia(self):
        self.verificar([])

    def test_uno(self):
        self.verificar([7])

    def test_repetidos(self):
        self.verificar([4, 2, 4, 1, 2])

    def test_ordenada(self):
        self.verificar(list(range(20)))

    def test_inversa(self):
        self.verificar(list(range(20, 0, -1)))

    def test_aleatoria(self):
        rng = Random(19)
        self.verificar([rng.randrange(100) for _ in range(100)])

    def test_insercion_extremos(self):
        for carta, comparaciones, movimientos in [(1, 4, 4), (10, 1, 0)]:
            mano, cont = [3, 5, 7, 9], crear_contador()
            insertar_carta(mano, carta, cont)
            self.assertEqual(mano, sorted(mano))
            self.assertEqual(cont, {"comparaciones": comparaciones, "movimientos": movimientos})

    def test_insercion_vacia(self):
        mano, cont = [], crear_contador()
        insertar_carta(mano, 2, cont)
        self.assertEqual(mano, [2])
        self.assertEqual(cont, crear_contador())

    def test_formula_selection(self):
        for datos in (list(range(8)), list(range(8, 0, -1)), [3]*8):
            cont = crear_contador()
            selection_sort(datos, cont)
            self.assertEqual(cont["comparaciones"], 28)
            self.assertLessEqual(cont["movimientos"], 7)

    def test_formula_insertion(self):
        for datos, esperado in [(list(range(8)), 7), (list(range(8, 0, -1)), 28)]:
            cont = crear_contador()
            insertion_sort(datos, cont)
            self.assertEqual(cont["comparaciones"], esperado)

    def test_traza(self):
        for metodo in (insertion_sort, selection_sort):
            mano, cont, traza = [3, 1, 2], crear_contador(), []
            metodo(mano, cont, traza)
            self.assertEqual(tuple(mano), traza[-1][0])
            self.assertEqual(cont, traza[-1][1])
            self.assertEqual(len(traza), sum(cont.values()))

    def test_baraja(self):
        mazo = crear_mazo(Random(1))
        self.assertEqual(len(mazo), 52)
        self.assertEqual(len(set(mazo)), 52)
        self.assertEqual(mazo, crear_mazo(Random(1)))


class PruebasCartas(unittest.TestCase):
    escalera = [("♥", v) for v in range(5, 9)]
    trio = [("♠", 13), ("♣", 13), ("♦", 13)]

    def test_escalera(self):
        self.assertTrue(detectar_combinaciones(self.escalera)["escalera"])

    def test_trio(self):
        self.assertTrue(detectar_combinaciones(sorted(self.trio))["trio"])

    def test_victoria(self):
        self.assertTrue(detectar_combinaciones(sorted(self.escalera + self.trio))["victoria"])

    def test_superposicion(self):
        mano = sorted(self.escalera + [("♣", 7), ("♦", 7), ("♠", 12)])
        self.assertFalse(detectar_combinaciones(mano)["victoria"])

    def test_cuatro_iguales(self):
        mano = sorted(self.escalera + [("♣", 7), ("♦", 7), ("♠", 7)])
        self.assertTrue(detectar_combinaciones(mano)["victoria"])

    def test_descarte_ganador(self):
        mano = sorted(self.escalera + self.trio + [("♠", 2)])
        self.assertEqual(mano[elegir_descarte(mano)], ("♠", 2))

    def test_sin_combinaciones(self):
        self.assertFalse(detectar_combinaciones([])["victoria"])


class PruebasJuego(unittest.TestCase):
    def test_reparto(self):
        j = Juego(1)
        self.assertEqual((len(j.mano_humano), len(j.mano_cpu), len(j.mazo)), (7, 7, 37))
        self.assertEqual(j.mano_humano, sorted(j.mano_humano))

    def test_robo_descarte(self):
        j = Juego(2)
        carta = j.descarte[-1]
        self.assertEqual(j.robar_humano("descarte"), carta)
        self.assertEqual(len(j.mano_humano), 8)
        j.descartar_humano(0)
        self.assertEqual(len(j.mano_humano), 7)

    def test_estado_invalido(self):
        j = Juego(1)
        with self.assertRaises(ValueError):
            j.descartar_humano(0)
        with self.assertRaises(ValueError):
            j.jugar_cpu()
        j.robar_humano()
        with self.assertRaises(ValueError):
            j.robar_humano()

    def test_cpu(self):
        j = Juego(1)
        j.robar_humano()
        j.descartar_humano(0)
        if not j.terminada:
            j.jugar_cpu()
            self.assertEqual(j.ultimo_cpu["comparaciones"], 28)

    def test_partidas_completas(self):
        for semilla in range(20):
            j = Juego(semilla)
            for _ in range(100):
                if j.terminada:
                    break
                j.robar_humano()
                j.descartar_humano(elegir_descarte(j.mano_humano))
                if not j.terminada:
                    j.jugar_cpu()
                cartas = j.mazo + j.descarte + j.mano_humano + j.mano_cpu
                self.assertEqual(len(cartas), 52)
                self.assertEqual(len(set(cartas)), 52)
            self.assertTrue(j.terminada)


class PruebasVisuales(unittest.TestCase):
    def test_baraja_grafica_completa(self):
        from visuales import imagen_original, imagen_carta, ARCHIVO
        self.assertTrue(ARCHIVO.is_file())
        firmas = set()
        for palo in ("♣", "♦", "♥", "♠"):
            for valor in range(1,14):
                imagen = imagen_original((palo,valor))
                self.assertEqual(imagen.width,75)
                self.assertIn(imagen.height,(112,113))
                firmas.add(imagen.tobytes())
                self.assertEqual(imagen_carta((palo,valor),80,120).size,(80,120))
        self.assertEqual(len(firmas),52)
        self.assertEqual(imagen_carta(None,80,120).size,(80,120))

    def test_geometria_mesa(self):
        from visuales import medidas_cartas
        for w,h in ((640,400),(850,480),(1100,600)):
            a,b,s = medidas_cartas(w,h)
            self.assertLessEqual(8*a+7*s+48,w)
            self.assertLessEqual(3*b+125,h+3)


class PruebasDosJugadores(unittest.TestCase):
    def test_alternancia_y_metricas(self):
        j = Juego(semilla=1, local=True)
        j.robar_humano("mazo")
        self.assertEqual(j.activo, "humano")
        self.assertGreaterEqual(j.ultimo_humano["comparaciones"],1)
        j.descartar_humano(0)
        self.assertEqual(j.activo,"cpu")
        self.assertEqual(j.fase,"robar")
        j.robar_humano("descarte")
        self.assertEqual(j.ultimo_cpu["comparaciones"],28)
        self.assertEqual(j.mano_activa,sorted(j.mano_activa))
        j.descartar_humano(0)
        if not j.terminada:
            self.assertEqual(j.activo,"humano")
            self.assertEqual(j.turno,2)
        self.assertEqual(len(set(j.mazo+j.descarte+j.mano_humano+j.mano_cpu)),52)

    def test_cpu_no_ordena_mano_persistente(self):
        j = Juego(1)
        j.robar_humano()
        j.descartar_humano(0)
        if not j.terminada:
            antes = j.mano_cpu.copy()
            j.jugar_cpu()
            if not j.terminada:
                self.assertEqual([c for c in antes if c in j.mano_cpu],
                                 [c for c in j.mano_cpu if c in antes])
            self.assertEqual(j.ultimo_cpu["comparaciones"],28)

    def test_partidas_locales(self):
        for semilla in range(12):
            j = Juego(semilla, local=True)
            for _ in range(37):
                if j.terminada:
                    break
                j.robar_humano()
                j.descartar_humano(elegir_descarte(j.mano_activa))
                cartas = j.mazo+j.descarte+j.mano_humano+j.mano_cpu
                self.assertEqual(len(cartas),52)
                self.assertEqual(len(set(cartas)),52)
            self.assertTrue(j.terminada)

    def test_cpu_prohibida_en_local(self):
        j = Juego(local=True)
        with self.assertRaises(ValueError):
            j.jugar_cpu()


class PruebasCierre(unittest.TestCase):
    def test_victoria_y_resumen(self):
        j = Juego(1)
        j.mano_humano = sorted([("♥",v) for v in range(5,9)]+[("♣",13),("♦",13),("♠",13),("♠",2)])
        j.fase = "descartar"
        j.descartar_humano(j.mano_humano.index(("♠",2)))
        self.assertEqual(j.ganador,"Humano")
        self.assertEqual(j.resumen()["ganador"],"Humano")
        self.assertTrue(j.terminada)

    def test_agotamiento(self):
        j = Juego(1,local=True)
        j.mano_humano = sorted([("♠",v) for v in (1,3,5,7,9,11,13)]+[("♥",2)])
        j.mazo = []
        j.fase = "descartar"
        j.descartar_humano(0)
        self.assertEqual(j.ganador,"Empate")

    def test_victoria_reparto(self):
        from unittest.mock import patch
        ganadora = [("♥",v) for v in range(5,9)]+[("♣",13),("♦",13),("♠",13)]
        otra = [("♠",v) for v in (1,3,5,7,9,11,12)]
        reparto = [c for par in zip(ganadora,otra) for c in par]
        mazo = [c for c in crear_mazo(Random(5)) if c not in reparto]+reparto[::-1]
        with patch("juego.crear_mazo",return_value=mazo):
            j = Juego()
        self.assertEqual(j.ganador,"Humano")
        self.assertEqual(j.cont_humano["comparaciones"],0)


if __name__ == "__main__":
    unittest.main(verbosity=2)

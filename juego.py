"""Motor independiente de la interfaz."""
from random import Random
from time import perf_counter
from algoritmos import crear_contador, insertar_carta, selection_sort
from cartas import crear_mazo, detectar_combinaciones, elegir_descarte, utilidad, nombre_carta


class Juego:
    """Partida humano contra CPU, con estados y métricas."""

    def __init__(self, semilla=None, visualizar=False):
        self.rng = Random(semilla)
        self.visualizar = visualizar
        self.nueva_partida()

    def nueva_partida(self):
        """Reparte siete cartas a cada participante."""
        self.mazo = crear_mazo(self.rng)
        self.mano_humano, self.mano_cpu = [], []
        reparto = crear_contador()
        for _ in range(7):
            insertar_carta(self.mano_humano, self.mazo.pop(), reparto)
            self.mano_cpu.append(self.mazo.pop())
        self.descarte = [self.mazo.pop()]
        self.cont_humano, self.cont_cpu = crear_contador(), crear_contador()
        self.ultimo_humano, self.ultimo_cpu = crear_contador(), crear_contador()
        self.tiempo_humano = self.tiempo_cpu = 0.0
        self.traza_humano, self.traza_cpu = [], []
        self.turno, self.fase, self.ganador = 1, "robar", None
        self.historial = ["Nueva partida. Roba una carta para comenzar."]

    @property
    def terminada(self):
        """Indica si hay resultado definitivo."""
        return self.fase == "fin"

    def combinaciones_humano(self):
        """Evalúa la mano del jugador."""
        return detectar_combinaciones(self.mano_humano)

    def _ordenar(self, humano, carta):
        cont, traza = crear_contador(), []
        inicio = perf_counter()
        if humano:
            insertar_carta(self.mano_humano, carta, cont, traza if self.visualizar else None)
        else:
            self.mano_cpu.append(carta)
            selection_sort(self.mano_cpu, cont, traza if self.visualizar else None)
        tiempo = perf_counter() - inicio
        sufijo = "humano" if humano else "cpu"
        setattr(self, "ultimo_" + sufijo, cont)
        setattr(self, "traza_" + sufijo, traza)
        total = getattr(self, "cont_" + sufijo)
        for clave in total:
            total[clave] += cont[clave]
        setattr(self, "tiempo_" + sufijo, getattr(self, "tiempo_" + sufijo) + tiempo)

    def robar_humano(self, origen="mazo"):
        """Roba e inserta la carta; después exige un descarte."""
        if self.fase != "robar" or origen not in ("mazo", "descarte"):
            raise ValueError("Robo no permitido.")
        pila = self.mazo if origen == "mazo" else self.descarte
        if not pila:
            raise ValueError("No hay cartas disponibles.")
        carta = pila.pop()
        self._ordenar(True, carta)
        self.fase = "descartar"
        self.historial.append(f"Robaste {nombre_carta(carta)} del {origen}.")
        return carta

    def descartar_humano(self, indice):
        """Retira una carta y evalúa la condición de victoria."""
        if self.fase != "descartar" or not 0 <= indice < len(self.mano_humano):
            raise ValueError("Descarta una carta válida después de robar.")
        carta = self.mano_humano.pop(indice)
        self.descarte.append(carta)
        self.historial.append(f"Descartaste {nombre_carta(carta)}.")
        self._evaluar(True)
        return carta

    def jugar_cpu(self):
        """Roba, ejecuta Selection Sort completo y descarta."""
        if self.fase != "cpu":
            raise ValueError("No es el turno de la CPU.")
        if not self.mazo:
            self.finalizar("Empate")
            return None
        # Robar del descarte si es útil; no repetirlo indefinidamente.
        usar_descarte = (self.descarte and self.turno % 2 == 0
                         and utilidad(self.descarte[-1], self.mano_cpu) >= 5)
        pila = self.descarte if usar_descarte else self.mazo
        carta = pila.pop()
        self.historial.append("CPU robó del " + ("descarte." if usar_descarte else "mazo."))
        self._ordenar(False, carta)
        carta = self.mano_cpu.pop(elegir_descarte(self.mano_cpu))
        self.descarte.append(carta)
        self.historial.append(f"CPU descartó {nombre_carta(carta)}.")
        self._evaluar(False)
        return carta

    def _evaluar(self, humano):
        mano = self.mano_humano if humano else self.mano_cpu
        if detectar_combinaciones(mano)["victoria"]:
            self.finalizar("Humano" if humano else "Computadora")
        elif not self.mazo:
            self.finalizar("Empate")
        elif humano:
            self.fase = "cpu"
        else:
            self.turno += 1
            self.fase = "robar"

    def finalizar(self, ganador):
        """Cierra la partida y conserva su resultado."""
        self.ganador, self.fase = ganador, "fin"
        self.historial.append(f"Resultado: {ganador}.")

    def resumen(self):
        """Retorna estadísticas de ordenamiento, sin el reparto inicial."""
        return {"ganador": self.ganador, "turnos": self.turno,
                "humano": {**self.cont_humano, "tiempo": self.tiempo_humano},
                "computadora": {**self.cont_cpu, "tiempo": self.tiempo_cpu}}

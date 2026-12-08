"""Motor común para humano contra CPU y dos humanos locales."""
from random import Random
from time import perf_counter
from algoritmos import crear_contador, insertar_carta, selection_sort
from cartas import crear_mazo, detectar_combinaciones, elegir_descarte, utilidad, nombre_carta


class Juego:
    """Conserva las 52 cartas y alterna estados robar, descartar, cpu y fin."""

    def __init__(self, semilla=None, visualizar=False, local=False):
        self.rng, self.visualizar, self.local = Random(semilla), visualizar, local
        self.nueva_partida()

    def nueva_partida(self):
        """Reparte siete cartas; en modo CPU conserva su orden de llegada."""
        self.mazo = crear_mazo(self.rng)
        self.mano_humano, self.mano_cpu = [], []
        for _ in range(7):
            insertar_carta(self.mano_humano, self.mazo.pop(), crear_contador())
            self.mano_cpu.append(self.mazo.pop())
        if self.local:
            selection_sort(self.mano_cpu, crear_contador())
        self.descarte = [self.mazo.pop()]
        self.cont_humano, self.cont_cpu = crear_contador(), crear_contador()
        self.ultimo_humano, self.ultimo_cpu = crear_contador(), crear_contador()
        self.tiempo_humano = self.tiempo_cpu = 0.0
        self.traza_humano, self.traza_cpu = [], []
        self.turno, self.fase, self.ganador = 1, "robar", None
        self.activo = "humano"
        self.historial = ["Nueva partida. Roba una carta para comenzar."]
        # Una mano ganadora al repartir también cuenta; no suma métricas de robo.
        segunda = self.mano_cpu.copy()
        selection_sort(segunda, crear_contador())
        gana1 = detectar_combinaciones(self.mano_humano)["victoria"]
        gana2 = detectar_combinaciones(segunda)["victoria"]
        if gana1 or gana2:
            self.finalizar("Empate" if gana1 and gana2 else self.nombre("humano" if gana1 else "cpu"))

    @property
    def terminada(self):
        """Indica si la partida ha terminado."""
        return self.fase == "fin"

    def nombre(self, lado):
        """Nombre visible de cada participante."""
        if self.local:
            return "Jugador 1" if lado == "humano" else "Jugador 2"
        return "Humano" if lado == "humano" else "Computadora"

    @property
    def mano_activa(self):
        """Mano del participante que juega localmente."""
        return self.mano_humano if self.activo == "humano" else self.mano_cpu

    def combinaciones_humano(self):
        """Evalúa la mano visible, ordenada por palo y valor."""
        return detectar_combinaciones(self.mano_activa)

    def _ordenar(self, humano, carta):
        """Inserta una carta o selecciona mínimos en toda una mano."""
        cont, traza = crear_contador(), []
        registro = traza if self.visualizar else None
        inicio = perf_counter()
        if humano:
            insertar_carta(self.mano_humano, carta, cont, registro)
            ordenada = self.mano_humano
        else:
            self.mano_cpu.append(carta)
            # CPU: ordena una copia de trabajo, conserva el orden de llegada.
            # P2: conserva la mano ordenada para mostrarla en su turno.
            ordenada = self.mano_cpu if self.local else self.mano_cpu.copy()
            selection_sort(ordenada, cont, registro)
        tiempo = perf_counter()-inicio
        lado = "humano" if humano else "cpu"
        setattr(self, "ultimo_"+lado, cont)
        setattr(self, "traza_"+lado, traza)
        total = getattr(self, "cont_"+lado)
        for clave in total:
            total[clave] += cont[clave]
        setattr(self, "tiempo_"+lado, getattr(self, "tiempo_"+lado)+tiempo)
        return ordenada

    def robar_humano(self, origen="mazo"):
        """Roba para el participante local activo y muestra su ordenamiento."""
        if self.fase != "robar" or origen not in ("mazo", "descarte"):
            raise ValueError("Robo no permitido.")
        pila = self.mazo if origen == "mazo" else self.descarte
        if not pila:
            raise ValueError("No hay cartas disponibles.")
        carta = pila.pop()
        self._ordenar(self.activo == "humano", carta)
        self.fase = "descartar"
        self.historial.append(f"{self.nombre(self.activo)} robó del {origen}.")
        return carta

    def descartar_humano(self, indice):
        """Descarta de la mano activa y verifica las combinaciones."""
        mano = self.mano_activa
        if self.fase != "descartar" or not 0 <= indice < len(mano):
            raise ValueError("Descarta una carta válida después de robar.")
        carta = mano.pop(indice)
        self.descarte.append(carta)
        self.historial.append(f"{self.nombre(self.activo)} descartó {nombre_carta(carta)}.")
        self._evaluar(self.activo == "humano", mano)
        return carta

    def jugar_cpu(self):
        """Roba, ordena temporalmente por selección y descarta con heurística."""
        if self.local or self.fase != "cpu":
            raise ValueError("No es el turno de la CPU.")
        if not self.mazo:
            self.finalizar("Empate")
            return None
        usar_descarte = (self.descarte and self.turno % 2 == 0
                         and utilidad(self.descarte[-1], self.mano_cpu) >= 5)
        pila = self.descarte if usar_descarte else self.mazo
        ordenada = self._ordenar(False, pila.pop())
        carta = ordenada.pop(elegir_descarte(ordenada))
        self.mano_cpu.remove(carta)
        self.descarte.append(carta)
        self.historial.append(f"CPU descartó {nombre_carta(carta)}.")
        self._evaluar(False, ordenada)
        return carta

    def _evaluar(self, humano, ordenada):
        """Comprueba victoria antes del agotamiento del mazo."""
        if detectar_combinaciones(ordenada)["victoria"]:
            self.finalizar(self.nombre("humano" if humano else "cpu"))
        elif not self.mazo:
            self.finalizar("Empate")
        elif humano:
            self.activo = "cpu" if self.local else "humano"
            self.fase = "robar" if self.local else "cpu"
        else:
            self.activo, self.fase = "humano", "robar"
            self.turno += 1

    def finalizar(self, ganador):
        """Registra el resultado definitivo."""
        self.ganador, self.fase = ganador, "fin"
        # Revelación final ordenada; fuera de los contadores de la partida.
        if not self.local:
            selection_sort(self.mano_cpu, crear_contador())
        self.historial.append(f"Resultado: {ganador}.")

    def resumen(self):
        """Totales de ordenamiento; excluye el reparto inicial."""
        return {"ganador": self.ganador, "turnos": self.turno,
                "humano": {**self.cont_humano, "tiempo": self.tiempo_humano},
                "computadora": {**self.cont_cpu, "tiempo": self.tiempo_cpu}}

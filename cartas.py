"""Baraja francesa y evaluación de combinaciones."""
from algoritmos import fisher_yates

PALOS = ("♠", "♣", "♥", "♦")
FIGURAS = {1: "A", 11: "J", 12: "Q", 13: "K"}


def crear_mazo(rng=None):
    """Construye y baraja las 52 cartas únicas."""
    mazo = [(p, v) for p in PALOS for v in range(1, 14)]
    fisher_yates(mazo, rng)
    return mazo


def nombre_carta(carta):
    """Representa una carta con su valor y palo."""
    p, v = carta
    return f"{FIGURAS.get(v, v)}{p}"


def detectar_combinaciones(mano):
    """Evalúa una mano ordenada de cartas únicas en O(n).

    Devuelve también los índices de una combinación para resaltarla.
    """
    frecuencias = [0] * 14
    for _, v in mano:
        frecuencias[v] += 1
    cantidad = sum(f >= 3 for f in frecuencias)
    escalera = ()
    trio = ()
    for i in range(len(mano) - 3):
        p, v = mano[i]
        if all(mano[i + j] == (p, v + j) for j in range(4)):
            ventana = tuple(range(i, i + 4))
            if not escalera:
                escalera = ventana
            # Al retirar la escalera, solo cambian cuatro frecuencias.
            restantes = cantidad - sum(frecuencias[k] == 3 for k in range(v, v + 4))
            if restantes:
                for k in range(1, 14):
                    if frecuencias[k] - int(v <= k < v + 4) >= 3:
                        trio = tuple(j for j, (_, valor) in enumerate(mano)
                                     if valor == k and j not in ventana)[:3]
                        return {"escalera": True, "trio": True, "victoria": True,
                                "indices_escalera": ventana, "indices_trio": trio}
    if cantidad:
        valor = next(k for k in range(1, 14) if frecuencias[k] >= 3)
        trio = tuple(i for i, (_, v) in enumerate(mano) if v == valor)[:3]
    return {"escalera": bool(escalera), "trio": bool(trio), "victoria": False,
            "indices_escalera": escalera, "indices_trio": trio}


def utilidad(carta, mano):
    """Puntúa parejas y vecinos del mismo palo."""
    p, v = carta
    return sum(3 if v == w else max(0, 4 - abs(v - w)) if p == q else 0
               for q, w in mano)


def elegir_descarte(mano):
    """Prioriza la victoria; luego elimina la carta menos útil."""
    if not mano:
        raise ValueError("Mano vacía.")
    for i in range(len(mano)):
        if detectar_combinaciones(mano[:i] + mano[i + 1:])["victoria"]:
            return i
    return min(range(len(mano)), key=lambda i: utilidad(mano[i], mano[:i] + mano[i + 1:]))

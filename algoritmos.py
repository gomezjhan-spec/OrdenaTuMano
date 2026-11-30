"""Ordenamientos propios. Un movimiento equivale a un intercambio."""
import random


def crear_contador():
    """Devuelve un contador nuevo."""
    return {"comparaciones": 0, "movimientos": 0}


def _evento(traza, datos, cont, tipo, i, j):
    if traza is not None:
        traza.append((tuple(datos), cont.copy(), tipo, i, j))


def _insertar_en_posicion(mano, j, cont, traza=None):
    """Inserta el elemento j en el prefijo ordenado."""
    while j > 0:
        cont["comparaciones"] += 1
        _evento(traza, mano, cont, "comparación", j - 1, j)
        if mano[j - 1] <= mano[j]:
            break
        mano[j - 1], mano[j] = mano[j], mano[j - 1]
        cont["movimientos"] += 1
        _evento(traza, mano, cont, "intercambio", j - 1, j)
        j -= 1


def insertar_carta(mano, carta, cont, traza=None):
    """Agrega e inserta una carta en la mano previamente ordenada."""
    mano.append(carta)
    _insertar_en_posicion(mano, len(mano) - 1, cont, traza)


def insertion_sort(mano, cont, traza=None):
    """Ordenamiento completo in situ por inserción."""
    for i in range(1, len(mano)):
        _insertar_en_posicion(mano, i, cont, traza)


def selection_sort(mano, cont, traza=None):
    """Ordena in situ seleccionando el mínimo del sufijo."""
    for i in range(len(mano) - 1):
        minimo = i
        for j in range(i + 1, len(mano)):
            cont["comparaciones"] += 1
            _evento(traza, mano, cont, "comparación", minimo, j)
            if mano[j] < mano[minimo]:
                minimo = j
        if minimo != i:
            mano[i], mano[minimo] = mano[minimo], mano[i]
            cont["movimientos"] += 1
            _evento(traza, mano, cont, "intercambio", i, minimo)


def fisher_yates(mazo, rng=None, cont=None):
    """Baraja uniformemente con intercambios propios."""
    rng = rng if rng is not None else random
    for i in range(len(mazo) - 1, 0, -1):
        j = rng.randint(0, i)
        if i != j:
            mazo[i], mazo[j] = mazo[j], mazo[i]
            if cont is not None:
                cont["movimientos"] += 1

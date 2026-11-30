"""Experimentos reproducibles con entradas equivalentes para ambos algoritmos."""
import argparse
import csv
import random
from pathlib import Path
from time import perf_counter
from algoritmos import crear_contador, insertion_sort, selection_sort, fisher_yates

TAMANOS = (100, 1000, 5000, 10000)
ESCENARIOS = ("ordenada", "inversa", "aleatoria")
SALIDA = Path(__file__).resolve().parent / "resultados"


def entrada(n, escenario, rng):
    """Genera claves distintas para validar las fórmulas exactas."""
    datos = list(range(n))
    if escenario == "inversa":
        datos.reverse()
    elif escenario == "aleatoria":
        fisher_yates(datos, rng)
    return datos


def ejecutar(tamanos=TAMANOS, semilla=42, progreso=None, salida=SALIDA):
    """Mide 24 configuraciones sin trazas y exporta CSV y gráficas."""
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    rng = random.Random(semilla)
    filas = []
    for n in tamanos:
        for escenario in ESCENARIOS:
            datos = entrada(n, escenario, rng)
            for algoritmo in (insertion_sort, selection_sort):
                copia, cont = datos.copy(), crear_contador()
                inicio = perf_counter()
                algoritmo(copia, cont)
                segundos = perf_counter() - inicio
                if copia != list(range(n)):
                    raise AssertionError("Ordenamiento incorrecto")
                fila = {"n": n, "escenario": escenario, "algoritmo": algoritmo.__name__,
                        **cont, "segundos": segundos}
                filas.append(fila)
                if progreso:
                    progreso(fila)
    with (salida / "mediciones.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    graficar(filas, salida)
    return filas


def graficar(filas, salida):
    """Contrasta operaciones observadas con curvas teóricas."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    for metrica in ("comparaciones", "movimientos", "segundos"):
        fig, ejes = plt.subplots(1, 3, figsize=(14, 4), layout="constrained")
        for eje, escenario in zip(ejes, ESCENARIOS):
            for algoritmo, color in [("insertion_sort", "#28765d"), ("selection_sort", "#466eaa")]:
                serie = [f for f in filas if f["escenario"] == escenario and f["algoritmo"] == algoritmo]
                eje.plot([f["n"] for f in serie], [f[metrica] for f in serie], "o-", color=color, label=algoritmo)
            if metrica == "comparaciones":
                ns = [f["n"] for f in serie]
                eje.plot(ns, [n*(n-1)/2 for n in ns], "--", label="n(n−1)/2", color="#999999")
                if escenario == "ordenada":
                    eje.plot(ns, [n-1 for n in ns], ":", label="n−1", color="#c28a34")
                elif escenario == "aleatoria":
                    eje.plot(ns, [n*(n-1)/4+n-sum(1/k for k in range(1,n+1)) for n in ns],
                             ":", color="#c28a34", label="E[C inserción]")
            eje.set_title(escenario.capitalize())
            eje.set_xlabel("Tamaño n")
            eje.set_ylabel(metrica)
            eje.set_xscale("log")
            eje.set_yscale("symlog", linthresh=1e-6 if metrica == "segundos" else 1)
            eje.grid(alpha=.2)
            eje.legend(fontsize=8)
        fig.savefig(salida / f"{metrica}.png", dpi=160)
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rapido", action="store_true", help="Prueba corta del laboratorio")
    args = parser.parse_args()
    ejecutar((10, 20, 50, 100) if args.rapido else TAMANOS, progreso=print,
             salida=SALIDA / "rapido" if args.rapido else SALIDA)

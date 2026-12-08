"""Regenera las gráficas con el CSV de la ejecución archivada."""
import csv
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent))
from laboratorio import graficar

if __name__ == "__main__":
    with (BASE/"mediciones.csv").open(encoding="utf-8") as archivo:
        datos = [{**r, **{k:int(r[k]) for k in ("n","comparaciones","movimientos")},
                  "segundos":float(r["segundos"])} for r in csv.DictReader(archivo)]
    graficar(datos,BASE)

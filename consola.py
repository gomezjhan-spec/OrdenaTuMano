"""Modo de juego en terminal, sin dependencias gráficas."""
from cartas import nombre_carta
from juego import Juego


def jugar():
    """Ejecuta una partida interactiva."""
    juego = Juego()
    while not juego.terminada:
        print(f"\nORDENA TU MANO · Ronda {juego.turno} · Mazo: {len(juego.mazo)}")
        print("  ".join(f"{i+1}:{nombre_carta(c)}" for i, c in enumerate(juego.mano_humano)))
        if juego.fase == "robar":
            tope = nombre_carta(juego.descarte[-1]) if juego.descarte else "vacío"
            opcion = input(f"[1] Mazo  [2] Descarte ({tope})  [0] Salir: ")
            if opcion == "0":
                return
            try:
                if opcion not in ("1", "2"):
                    raise ValueError("Opción inválida.")
                juego.robar_humano("mazo" if opcion == "1" else "descarte")
                print("Insertion Sort:", juego.ultimo_humano)
            except ValueError as error:
                print(error)
        elif juego.fase == "descartar":
            estado = juego.combinaciones_humano()
            print("Escalera:", estado["escalera"], "| Trío:", estado["trio"])
            opcion = input("Número de carta para descartar (0 para salir): ")
            if opcion == "0":
                return
            try:
                juego.descartar_humano(int(opcion) - 1)
            except ValueError:
                print("Elige un número de carta válido.")
        else:
            juego.jugar_cpu()
            print(juego.historial[-1], "| Selection Sort:", juego.ultimo_cpu)
    print("\nResultado:", juego.resumen())


if __name__ == "__main__":
    jugar()

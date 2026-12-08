"""Juego en terminal: CPU o dos participantes locales."""
from cartas import nombre_carta
from juego import Juego


def jugar(local=False):
    """Ejecuta una partida interactiva con privacidad en modo local."""
    juego = Juego(local=local)
    anterior = None
    while not juego.terminada:
        if juego.fase == "cpu":
            juego.jugar_cpu()
            print(juego.historial[-1], "| Selection Sort:", juego.ultimo_cpu)
            continue
        if local and anterior != juego.activo:
            print("\n"*40)
            input(f"Entrega el equipo a {juego.nombre(juego.activo)} y pulsa Enter.")
            anterior = juego.activo
        print(f"\n{juego.nombre(juego.activo)} · Ronda {juego.turno} · Mazo: {len(juego.mazo)}")
        print("  ".join(f"{i+1}:{nombre_carta(c)}" for i,c in enumerate(juego.mano_activa)))
        if juego.fase == "robar":
            tope = nombre_carta(juego.descarte[-1]) if juego.descarte else "vacío"
            opcion = input(f"[1] Mazo [2] Descarte ({tope}) [0] Salir: ")
            if opcion == "0":
                return
            try:
                if opcion not in ("1","2"):
                    raise ValueError("Opción inválida.")
                juego.robar_humano("mazo" if opcion == "1" else "descarte")
                print("Operaciones del robo:", getattr(juego,"ultimo_"+juego.activo))
            except ValueError as error:
                print(error)
        else:
            estado = juego.combinaciones_humano()
            print("Escalera:", estado["escalera"], "| Trío:", estado["trio"])
            opcion = input("Número de carta para descartar (0 para salir): ")
            if opcion == "0":
                return
            try:
                juego.descartar_humano(int(opcion)-1)
            except ValueError:
                print("Elige un número de carta válido.")
    resumen = juego.resumen()
    print("\nResultado:", juego.ganador)
    print(juego.nombre("humano"), "Insertion Sort:", resumen["humano"])
    print(juego.nombre("cpu"), "Selection Sort:", resumen["computadora"])


if __name__ == "__main__":
    jugar()

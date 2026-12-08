"""Punto de entrada del proyecto."""
import argparse


def main():
    """Selecciona GUI o consola."""
    parser = argparse.ArgumentParser(description="Ordena tu mano")
    parser.add_argument("--consola", action="store_true")
    parser.add_argument("--dos-jugadores", action="store_true", help="Modo local en consola")
    args = parser.parse_args()
    if args.consola or args.dos_jugadores:
        from consola import jugar
        jugar(local=args.dos_jugadores)
    else:
        from interfaz import iniciar
        iniciar()


if __name__ == "__main__":
    main()

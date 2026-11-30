"""Punto de entrada del proyecto."""
import argparse


def main():
    parser = argparse.ArgumentParser(description="Ordena tu mano")
    parser.add_argument("--consola", action="store_true")
    args = parser.parse_args()
    if args.consola:
        from consola import jugar
        jugar()
    else:
        from interfaz import iniciar
        iniciar()


if __name__ == "__main__":
    main()

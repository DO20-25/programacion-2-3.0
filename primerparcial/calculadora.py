import math


def sumar(a: float, b: float) -> float:
    return a + b


def restar(a: float, b: float) -> float:
    return a - b


def multiplicar(a: float, b: float) -> float:
    return a * b


def dividir(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("No se puede dividir entre 0.")
    return a / b


def potencia(base: float, exponente: float) -> float:
    return base ** exponente


def raiz(numero: float, indice: int = 2) -> float:
    if indice <= 0:
        raise ValueError("El índice de la raíz debe ser un entero positivo.")

    # Para índice par y número negativo, el resultado en reales no existe.
    if indice % 2 == 0 and numero < 0:
        raise ValueError("Para raíces de índice par, el número no puede ser negativo (en reales).")

    return numero ** (1 / indice)


def _leer_float(prompt: str) -> float:
    while True:
        try:
            return float(input(prompt))
        except ValueError:
            print("Entrada inválida. Ingrese un número (ej: 3, 2.5, -1.2).")


def _leer_int(prompt: str) -> int:
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Entrada inválida. Ingrese un entero (ej: 2, 3, 4).")


def main() -> None:
    menu = (
        "\n=== CALCULADORA SIMPLE ===\n"
        "1) Sumar\n"
        "2) Restar\n"
        "3) Multiplicar\n"
        "4) Dividir\n"
        "5) Potencia (a^b)\n"
        "6) Raíz (raíz con índice)\n"
        "7) Salir\n"
    )

    while True:
        print(menu)
        opcion = input("Seleccione una opción (1-7): ").strip()

        if opcion == "1":
            a = _leer_float("Ingrese a: ")
            b = _leer_float("Ingrese b: ")
            print(f"Resultado: {sumar(a, b)}")

        elif opcion == "2":
            a = _leer_float("Ingrese a: ")
            b = _leer_float("Ingrese b: ")
            print(f"Resultado: {restar(a, b)}")

        elif opcion == "3":
            a = _leer_float("Ingrese a: ")
            b = _leer_float("Ingrese b: ")
            print(f"Resultado: {multiplicar(a, b)}")

        elif opcion == "4":
            a = _leer_float("Ingrese a: ")
            b = _leer_float("Ingrese b: ")
            try:
                print(f"Resultado: {dividir(a, b)}")
            except ZeroDivisionError as e:
                print(f"Error: {e}")

        elif opcion == "5":
            base = _leer_float("Ingrese la base: ")
            exponente = _leer_float("Ingrese el exponente: ")
            print(f"Resultado: {potencia(base, exponente)}")

        elif opcion == "6":
            numero = _leer_float("Ingrese el número: ")
            indice = _leer_int("Ingrese el índice (2 para raíz cuadrada, 3 para cúbica, etc.): ")
            try:
                print(f"Resultado: {raiz(numero, indice)}")
            except (ValueError, ZeroDivisionError) as e:
                print(f"Error: {e}")

        elif opcion == "7":
            print("Saliendo...")
            break

        else:
            print("Opción inválida. Ingrese un número entre 1 y 7.")


if __name__ == "__main__":
    main()


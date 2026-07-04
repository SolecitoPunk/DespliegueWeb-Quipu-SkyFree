"""
Spaceman Clon - Juego de terminal
===================================
Réplica de la dinámica de un crash game: el multiplicador sube en
tiempo real, tú decides cuándo "cobrar" presionando cualquier tecla.
Si el astronauta choca antes de que cobres, pierdes esa ronda.

Este script NO da recomendaciones, NO sugiere cuándo retirarte, y
NO analiza tu historial para "predecir" nada. Solo genera rondas
independientes con una dinámica similar a la del juego real, para
que practiques tu propio criterio de riesgo con datos ficticios
(no reales, no dinero real).

Requiere: Python 3, ejecutar en una terminal real (no funciona bien
en notebooks tipo Colab/Jupyter por el manejo de input en tiempo real).

Uso:
    python3 spaceman_clon.py
"""

import random
import select
import sys
import termios
import time
import tty

HOUSE_EDGE = 0.03          # ajustable
VELOCIDAD_BASE = 0.08      # segundos entre "ticks" del multiplicador
APUESTA = 1.0               # unidades ficticias por ronda


def generar_punto_crash(house_edge=HOUSE_EDGE):
    """Genera el punto de choque de la ronda, oculto hasta que ocurre."""
    u = random.random()
    if u == 0:
        u = 1e-9
    crash_point = (1 - house_edge) / u
    return max(1.00, round(crash_point, 2))


def tecla_presionada(timeout=0.0):
    """Revisa (sin bloquear) si hay una tecla esperando en stdin."""
    dr, _, _ = select.select([sys.stdin], [], [], timeout)
    return bool(dr)


def jugar_ronda(saldo, num_ronda):
    crash_point = generar_punto_crash()

    print(f"\n{'='*50}")
    print(f"--- Ronda {num_ronda} | Apuesta: {APUESTA:.2f} | Saldo actual: {saldo:.2f} ---")
    print("Despegando... presiona cualquier tecla para cobrar.\n")
    sys.stdout.flush()
    time.sleep(0.6)

    multiplicador = 1.00
    cobrado = False

    while True:
        incremento = 0.01 + (multiplicador - 1) * 0.005
        multiplicador = round(multiplicador + incremento, 2)

        # Se limpia toda la línea antes de escribir, para que no queden
        # residuos del número anterior (eso también puede dar sensación
        # de "salto" visual aunque el valor internamente sea correcto).
        sys.stdout.write("\r\033[K")
        sys.stdout.write(f"   🚀 {multiplicador:.2f}x")
        sys.stdout.flush()

        if tecla_presionada(VELOCIDAD_BASE):
            sys.stdin.read(1)  # limpiar la tecla leída
            cobrado = True
            break

        if multiplicador >= crash_point:
            break

    print()  # cierra la línea del vuelo actual, definitivamente

    if cobrado and multiplicador < crash_point:
        ganancia = APUESTA * (multiplicador - 1)
        saldo += ganancia
        print(f"✅ Cobraste en {multiplicador:.2f}x. Ganaste {ganancia:+.2f}. "
              f"(El astronauta iba a chocar en {crash_point:.2f}x)")
    else:
        saldo -= APUESTA
        print(f"💥 Chocó en {crash_point:.2f}x. Perdiste {APUESTA:.2f}.")

    return saldo


def main():
    print("=" * 50)
    print("  SPACEMAN CLON - juego de práctica (dinero ficticio)")
    print("=" * 50)
    print("Cada ronda es independiente. No hay patrones que explotar.")
    print("Presiona Ctrl+C en cualquier momento para salir.\n")

    saldo = 0.0
    ronda = 1

    fd = sys.stdin.fileno()
    config_original = termios.tcgetattr(fd)

    try:
        tty.setcbreak(fd)  # modo carácter-por-carácter, sin esperar Enter
        while True:
            saldo = jugar_ronda(saldo, ronda)
            ronda += 1

            for i in (3, 2, 1):
                sys.stdout.write(f"\r   Siguiente ronda en {i}...   ")
                sys.stdout.flush()
                time.sleep(0.5)
            sys.stdout.write("\r" + " " * 30 + "\r")
            sys.stdout.flush()
    except KeyboardInterrupt:
        print(f"\n\nSesión terminada. Saldo ficticio final: {saldo:+.2f} "
              f"después de {ronda - 1} rondas.")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, config_original)


if __name__ == "__main__":
    main()

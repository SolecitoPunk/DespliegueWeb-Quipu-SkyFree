"""
Generador de retiro aleatorio + simulador de sesiones
------------------------------------------------------
Objetivo: en lugar de que TÚ decidas manualmente cuándo retirar
(lo cual tiende a seguir patrones inconscientes), este script
genera un multiplicador objetivo de forma aleatoria, dentro de
un rango que tú calibras según tu tolerancia al riesgo.

IMPORTANTE (léelo antes de usarlo):
Este script NO predice el resultado del juego ni te da ventaja
matemática. El motor del juego (Spaceman u otros "crash games")
usa su propio RNG certificado, independiente de cualquier cosa
que hagas de tu lado. Lo único que este script hace es evitar
que TU PROPIA elección de cuándo cobrar siga un patrón repetitivo.
La simulación de abajo también te muestra, con números reales,
que el resultado esperado a largo plazo sigue siendo negativo
(house edge), sin importar qué tan aleatoria sea tu estrategia.

Uso típico en Colab: ejecutar la celda y ajustar los parámetros
en la sección "CONFIGURACIÓN".
"""

import random

# ============================================================
# CONFIGURACIÓN (ajusta estos valores a tu gusto)
# ============================================================

# Rango de multiplicadores objetivo que estás dispuesto a considerar
MULT_MIN = 1      # el más conservador que aceptarías
MULT_MAX = 100.00      # el más arriesgado que aceptarías

# Sesgo de la distribución: "uniforme", "conservador" o "arriesgado"
# - uniforme: todos los valores en el rango son igual de probables
# - conservador: más probabilidad de elegir valores bajos (retiros tempranos)
# - arriesgado: más probabilidad de elegir valores altos
SESGO = "conservador"

# Monto de apuesta fijo por ronda (para la simulación)
APUESTA = 1.0

# Número de rondas a simular
N_RONDAS = 500

# House edge típico de estos juegos (ajusta si conoces el valor real
# publicado por el proveedor; muchos crash games rondan 1%-5%)
HOUSE_EDGE = 0.03


def generar_objetivo_retiro():
    """Genera un multiplicador objetivo aleatorio de retiro."""
    if SESGO == "uniforme":
        return round(random.uniform(MULT_MIN, MULT_MAX), 2)
    elif SESGO == "conservador":
        # triangular con moda cerca del mínimo
        return round(random.triangular(MULT_MIN, MULT_MAX, MULT_MIN), 2)
    elif SESGO == "arriesgado":
        # triangular con moda cerca del máximo
        return round(random.triangular(MULT_MIN, MULT_MAX, MULT_MAX), 2)
    else:
        raise ValueError("SESGO debe ser 'uniforme', 'conservador' o 'arriesgado'")


def generar_resultado_crash():
    """
    Simula el punto de 'choque' del astronauta usando una distribución
    típica de crash games (Pareto invertida), calibrada para que el
    house edge configurado se cumpla en promedio. Esto es SOLO una
    aproximación para fines ilustrativos, no el algoritmo real del juego.
    """
    u = random.random()
    # Distribución común en crash games: P(crash >= x) = (1 - edge) / x
    if u == 0:
        u = 1e-9
    crash_point = (1 - HOUSE_EDGE) / u
    return max(1.00, round(crash_point, 2))


def simular_sesion(n_rondas=N_RONDAS):
    saldo = 0.0
    historial = []

    for _ in range(n_rondas):
        objetivo = generar_objetivo_retiro()
        crash = generar_resultado_crash()

        if crash >= objetivo:
            ganancia = APUESTA * (objetivo - 1)
            saldo += ganancia
            resultado = "GANADA"
        else:
            saldo -= APUESTA
            ganancia = -APUESTA
            resultado = "PERDIDA"

        historial.append({
            "objetivo_retiro": objetivo,
            "punto_crash": crash,
            "resultado": resultado,
            "ganancia_neta": round(ganancia, 2),
            "saldo_acumulado": round(saldo, 2),
        })

    return historial


if __name__ == "__main__":
    # Ejemplo de uso rápido: solo generar un objetivo para tu próxima jugada
    print("Tu próximo objetivo de retiro sugerido (aleatorio):",
          generar_objetivo_retiro())

    print("\nSimulando", N_RONDAS, "rondas para mostrar el comportamiento real...\n")
    historial = simular_sesion()

    saldo_final = historial[-1]["saldo_acumulado"]
    ganadas = sum(1 for h in historial if h["resultado"] == "GANADA")
    perdidas = N_RONDAS - ganadas

    print(f"Rondas ganadas:  {ganadas} ({ganadas/N_RONDAS:.1%})")
    print(f"Rondas perdidas: {perdidas} ({perdidas/N_RONDAS:.1%})")
    print(f"Saldo final simulado: {saldo_final:+.2f} unidades de apuesta")
    print(f"\nEsto ilustra por qué, sin importar qué tan aleatoria sea tu")
    print(f"estrategia de retiro, el resultado esperado a largo plazo")
    print(f"sigue estando determinado por el house edge del juego "
          f"({HOUSE_EDGE:.1%}), no por tu método de elección.")

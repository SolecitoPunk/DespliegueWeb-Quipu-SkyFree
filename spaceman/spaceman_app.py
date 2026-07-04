"""
Spaceman - Asistente de Estrategia Aleatoria
=============================================
App en Streamlit para:
1. Registrar tus jugadas reales (multiplicador al que cobraste o
   punto de choque observado).
2. Generar un objetivo de retiro ALEATORIO para tu próxima ronda,
   calibrado (opcionalmente) con estadísticas de tu propio historial.
3. Comparar tu distribución real vs. la distribución teórica esperada
   de un crash game estándar, para verificar si tu juego se comporta
   como el modelo de la industria.

IMPORTANTE: Esta app NO predice el resultado de la siguiente ronda.
Cada ronda es independiente del historial. El generador de objetivo
de retiro es aleatorio; usa tu historial solo para calibrar el RANGO
de riesgo que tú mismo defines, nunca para "adivinar" el próximo
resultado.

Cómo correr:
    pip install streamlit pandas numpy matplotlib
    streamlit run spaceman_app.py
"""

import os
import random
from datetime import datetime

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

DATA_FILE = "spaceman_historial.csv"
HOUSE_EDGE_DEFAULT = 0.03  # 3%, ajustable en la barra lateral

st.set_page_config(page_title="Spaceman - Estrategia Aleatoria", page_icon="🚀", layout="wide")


# ============================================================
# FUNCIONES DE DATOS
# ============================================================

def cargar_historial():
    if os.path.exists(DATA_FILE):
        return pd.read_csv(DATA_FILE, parse_dates=["timestamp"])
    return pd.DataFrame(columns=["timestamp", "multiplicador"])


def guardar_historial(df):
    df.to_csv(DATA_FILE, index=False)


def agregar_registro(df, valor):
    nuevo = pd.DataFrame([{
        "timestamp": datetime.now(),
        "multiplicador": valor
    }])
    df = pd.concat([df, nuevo], ignore_index=True)
    guardar_historial(df)
    return df


# ============================================================
# FUNCIONES DE PROBABILIDAD
# ============================================================

def prob_teorica_mayor_igual(x, house_edge):
    """P(crash >= x) según el modelo estándar de crash games."""
    x = np.maximum(x, 1.0)
    return (1 - house_edge) / x


def generar_objetivo_retiro(minimo, maximo, sesgo):
    if sesgo == "Uniforme":
        return round(random.uniform(minimo, maximo), 2)
    elif sesgo == "Conservador":
        return round(random.triangular(minimo, maximo, minimo), 2)
    elif sesgo == "Arriesgado":
        return round(random.triangular(minimo, maximo, maximo), 2)
    else:
        return round(random.uniform(minimo, maximo), 2)


# ============================================================
# BARRA LATERAL: CONFIGURACIÓN
# ============================================================

st.sidebar.header("⚙️ Configuración")

house_edge = st.sidebar.slider(
    "House edge estimado del juego (%)",
    min_value=0.5, max_value=10.0, value=HOUSE_EDGE_DEFAULT * 100, step=0.5
) / 100

sesgo = st.sidebar.selectbox(
    "Sesgo del generador aleatorio",
    ["Conservador", "Uniforme", "Arriesgado"],
    help="Conservador = más probabilidad de objetivos bajos. "
         "Arriesgado = más probabilidad de objetivos altos."
)

usar_historial_para_rango = st.sidebar.checkbox(
    "Calibrar rango automáticamente con mi historial real", value=True
)

st.sidebar.markdown("---")
st.sidebar.caption(
    "Recordatorio: esta app no predice resultados. Cada ronda es "
    "independiente. El house edge garantiza una expectativa negativa "
    "a largo plazo sin importar la estrategia de retiro."
)


# ============================================================
# ESTADO / CARGA DE DATOS
# ============================================================

if "historial" not in st.session_state:
    st.session_state.historial = cargar_historial()

df = st.session_state.historial

st.title("🚀 Spaceman - Asistente de Estrategia Aleatoria")

# ============================================================
# PASO 1: CAPTURA INICIAL (si hay menos de 5 registros)
# ============================================================

if len(df) < 5:
    st.subheader(f"Ingresa tus primeros {5 - len(df)} movimientos para comenzar")
    st.caption(
        "Estos datos son solo para calibrar tu rango de riesgo personal, "
        "no para predecir resultados futuros."
    )

    with st.form("form_inicial"):
        valor = st.number_input(
            "Multiplicador de la jugada (ej. 1.45, 2.30, 8.90)",
            min_value=1.00, max_value=1000.00, value=1.50, step=0.01, format="%.2f"
        )
        submitted = st.form_submit_button("Agregar")
        if submitted:
            st.session_state.historial = agregar_registro(df, valor)
            st.rerun()

    st.info(f"Progreso: {len(df)} / 5 registros iniciales")
    st.stop()  # No mostrar el resto de la app hasta completar los 5 iniciales


# ============================================================
# PASO 2: REGISTRO CONTINUO DE NUEVAS JUGADAS
# ============================================================

col_izq, col_der = st.columns([1, 1])

with col_izq:
    st.subheader("📝 Registrar nueva jugada real")
    with st.form("form_nuevo", clear_on_submit=True):
        nuevo_valor = st.number_input(
            "Multiplicador observado",
            min_value=1.00, max_value=1000.00, value=1.50, step=0.01, format="%.2f"
        )
        submitted_new = st.form_submit_button("Guardar registro")
        if submitted_new:
            st.session_state.historial = agregar_registro(df, nuevo_valor)
            st.success(f"Registrado: {nuevo_valor:.2f}x")
            st.rerun()

    st.caption(f"Total de registros guardados: {len(df)}")

    with st.expander("Ver / descargar historial completo"):
        st.dataframe(df.sort_values("timestamp", ascending=False), use_container_width=True)
        st.download_button(
            "Descargar CSV",
            df.to_csv(index=False).encode("utf-8"),
            file_name="spaceman_historial.csv",
            mime="text/csv"
        )


# ============================================================
# PASO 3: GENERADOR DE OBJETIVO ALEATORIO
# ============================================================

with col_der:
    st.subheader("🎲 Objetivo de retiro para tu próxima ronda")

    if usar_historial_para_rango and len(df) >= 5:
        p25 = float(np.percentile(df["multiplicador"], 25))
        p75 = float(np.percentile(df["multiplicador"], 75))
        rango_min = max(1.00, round(p25, 2))
        rango_max = round(p75, 2)
        st.caption(
            f"Rango calibrado con tu historial (percentil 25–75): "
            f"{rango_min:.2f}x – {rango_max:.2f}x"
        )
    else:
        rango_min = st.number_input("Mínimo manual", min_value=1.00, value=1.20, step=0.05)
        rango_max = st.number_input("Máximo manual", min_value=1.01, value=5.00, step=0.05)

    if st.button("🎯 Generar objetivo aleatorio", use_container_width=True):
        objetivo = generar_objetivo_retiro(rango_min, rango_max, sesgo)
        st.metric("Tu objetivo de retiro sugerido", f"{objetivo:.2f}x")
        prob = prob_teorica_mayor_igual(objetivo, house_edge)
        st.caption(
            f"Probabilidad teórica de que una ronda llegue a este valor "
            f"o más: ~{prob:.1%} (dato informativo, no garantiza nada "
            f"en tu próxima ronda específica)."
        )


# ============================================================
# PASO 4: ESTADÍSTICAS Y COMPARACIÓN REAL VS. TEÓRICA
# ============================================================

st.markdown("---")
st.subheader("📊 Tu historial real vs. distribución teórica esperada")

datos = df["multiplicador"].values

c1, c2, c3, c4 = st.columns(4)
c1.metric("Rondas registradas", len(datos))
c2.metric("Promedio", f"{np.mean(datos):.2f}x")
c3.metric("Mediana", f"{np.median(datos):.2f}x")
c4.metric("Máximo observado", f"{np.max(datos):.2f}x")

fig, ax = plt.subplots(figsize=(9, 4.5))

# Histograma real (normalizado como densidad)
ax.hist(datos, bins=min(30, max(5, len(datos) // 3)), density=True,
        alpha=0.6, label="Tu historial real", color="#4C72B0")

# Curva teórica: derivada de P(crash >= x) = (1-edge)/x
x_vals = np.linspace(1.0, max(datos.max(), 10), 500)
# densidad teórica: f(x) = (1-edge) / x^2  para x >= 1
densidad_teorica = (1 - house_edge) / (x_vals ** 2)
ax.plot(x_vals, densidad_teorica, color="#C44E52", linewidth=2,
        label="Distribución teórica esperada")

ax.set_xlabel("Multiplicador")
ax.set_ylabel("Densidad")
ax.set_xlim(1, min(50, max(datos.max() * 1.2, 10)))
ax.legend()
ax.set_title("Comparación de tu historial contra el modelo estándar de crash games")

st.pyplot(fig)

st.caption(
    "Si tu histograma se parece razonablemente a la curva roja, tu juego "
    "se comporta como un crash game estándar (sin sesgos explotables). "
    "Con pocos datos, es normal ver diferencias solo por variación "
    "estadística — no es evidencia de patrones reales hasta tener "
    "muestras grandes (varios cientos de rondas)."
)

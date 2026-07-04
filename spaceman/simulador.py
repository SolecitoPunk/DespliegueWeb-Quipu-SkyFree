import streamlit as st
import pandas as pd
import numpy as np

# Configuración de la interfaz de la aplicación
st.set_page_config(page_title="Analizador de Secuencias Spaceman", layout="centered")

st.title("📊 Analizador Pedagógico de Secuencias Pseudoaleatorias")
st.write("""
Este software interactivo analiza las frecuencias de transición empíricas en series de tiempo discretas.
Su objetivo pedagógico es demostrar visualmente cómo, en un sistema sin memoria (independencia estocástica),
la distribución del 'siguiente paso' tras un patrón específico converge hacia la probabilidad global del sistema,
desmitificando la predictibilidad a corto plazo.
""")

# Datos empíricos provistos organizados por sesiones
sesiones = {
    "Sesión 1 (182 jugadas)": "132123223321222223322322112312313111222311312333213322312123222233332321323222313211212231321222211211212223121332211322332233212321311332222331222222223222112122212222331222233123",
    "Sesión 2 (48 jugadas)": "111122222212222332221212222322332121112222231112",
    "Sesión 3 (19 jugadas)": "1221211211221112321",
    "Sesión 4 (12 jugadas)": "111131222211",
    "Sesión 5 (115 jugadas)": "121212212312211122332122231121322222113123112211223222121113331213222233232232233233222232331222112313222322312"
}

# Selección de la muestra de datos
opcion_datos = st.selectbox(
    "Selecciona el conjunto de datos a analizar:", 
    ["Todas las sesiones combinadas"] + list(sesiones.keys())
)

if opcion_datos == "Todas las sesiones combinadas":
    secuencia_completa = "".join(sesiones.values())
else:
    secuencia_completa = sesiones[opcion_datos]

st.info(f"⚡ **Tamaño de la muestra actual ($N$):** {len(secuencia_completa)} iteraciones registradas.")

# Control de entrada para el patrón de búsqueda
patron = st.text_input("Introduce el patrón de N-pasos a buscar:", value="13212")

# Validación de la entrada
if not all(c in "123" for c in patron) or len(patron) == 0:
    st.error("⚠️ Error: El patrón debe contener únicamente los dígitos 1, 2 o 3 y no estar vacío.")
else:
    n_patron = len(patron)
    siguiente_paso_conteos = {"1": 0, "2": 0, "3": 0}
    coincidencias = 0
    
    # Algoritmo de ventana deslizante para encontrar transiciones históricas
    for i in range(len(secuencia_completa) - n_patron):
        ventana = secuencia_completa[i:i+n_patron]
        if ventana == patron:
            elemento_siguiente = secuencia_completa[i+n_patron]
            siguiente_paso_conteos[elemento_siguiente] += 1
            coincidencias += 1

    st.subheader(f"🔍 Análisis del Patrón Condicional: `{patron}`")
    st.write(f"El patrón seleccionado se repitió un total de **{coincidencias}** veces en el historial.")

    # Frecuencias globales de la muestra para contraste (Línea base)
    global_conteos = {
        "1": secuencia_completa.count("1"), 
        "2": secuencia_completa.count("2"), 
        "3": secuencia_completa.count("3")
    }
    total_global = sum(global_conteos.values())

    if coincidencias > 0:
        # Construcción del DataFrame para análisis estadístico y gráficos
        df_analisis = pd.DataFrame({
            "Estado Evaluado": [
                "Estado 1 (Éxito ≥ x2.0)", 
                "Estado 2 (Riesgo < x2.0)", 
                "Estado 3 (Excelente > x4.5)"
            ],
            "Probabilidad Post-Patrón (%)": [
                (siguiente_paso_conteos["1"] / coincidencias) * 100,
                (siguiente_paso_conteos["2"] / coincidencias) * 100,
                (siguiente_paso_conteos["3"] / coincidencias) * 100
            ],
            "Probabilidad Marginal Global (%)": [
                (global_conteos["1"] / total_global) * 100,
                (global_conteos["2"] / total_global) * 100,
                (global_conteos["3"] / total_global) * 100
            ]
        }).set_index("Estado Evaluado")

        # Despliegue de métricas
        st.dataframe(df_analisis.round(2))
        
        st.write("### 📈 Contraste Visual de Distribuciones")
        st.bar_chart(df_analisis)

        # Notas metodológicas avanzadas
        st.markdown("""
        ### 🧠 Lecciones del Experimento Numérico
        
        1. **La ilusión de la asimetría por muestra pequeña ($n$ bajo):** Si tu patrón es largo (como un código de 5 dígitos), aparecerá muy pocas veces en el texto. Verás que la probabilidad *Post-Patrón* puede distorsionarse drásticamente (por ejemplo, mostrando que el Estado 2 sale el 100% de las veces). Esto **no es una regla del juego**, es una fluctuación estocástica estándar debida a la falta de datos suficientes.
           
        2. **Independencia Dinámica (Proceso de Markov de Orden 0):**
           Si el algoritmo del casino genera los coeficientes mediante funciones hash criptográficas irreversibles (como SHA-256), la probabilidad condicional colapsa a la probabilidad global:
        """)
        st.latex(r"P(X_{t+1} = j \mid X_t, X_{t-1}, \dots, X_{t-n}) = P(X_{t+1} = j)")
        st.markdown("""
           Es decir, la distribución real del sistema permanece invariante. Modificar la longitud de tu patrón a un solo dígito (ej. buscar solo `2`) aumentará las muestras y verás cómo ambas columnas se nivelan casi a la perfección.
        """)
    else:
        st.warning("No se registraron transiciones posteriores para este patrón específico. Intenta reduciendo la longitud de la cadena (ej. usa un patrón de 2 o 3 dígitos) para aumentar la población de estudio.")

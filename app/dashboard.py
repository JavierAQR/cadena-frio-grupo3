"""Interfaz web (Streamlit): monitoreo en tiempo real y análisis con IA."""
import os
import sys
import time

# Streamlit solo agrega la carpeta del script al path; agregamos la raíz del proyecto.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import streamlit as st

from app import ai_assistant, config, storage

st.set_page_config(page_title="Cadena de frío - Grupo 3", page_icon="🧊", layout="wide")

COLORES = {"OK": "🟢", "ALERTA": "🟠", "CRITICO": "🔴"}

st.title("🧊 Monitoreo de cadena de frío de vacunas")
st.caption("Grupo 3 · Posta médica · IoT + IA + Docker + CI/CD")

with st.sidebar:
    st.header("Configuración")
    n = st.slider("Lecturas a mostrar", 20, 200, 60, step=10)
    auto = st.checkbox("Actualizar cada 5 segundos", value=True)
    st.markdown(f"**Rango permitido:** {config.TEMP_MIN} °C a {config.TEMP_MAX} °C")
    st.markdown(f"**Tópico MQTT:** `{config.MQTT_TOPIC}`")

lecturas = storage.ultimas(n)

if not lecturas:
    st.info("Aún no hay lecturas. Inicia el sensor simulado y el colector.")
else:
    df = pd.DataFrame(lecturas)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    ultima = lecturas[-1]
    anterior = lecturas[-2]["temperatura"] if len(lecturas) > 1 else ultima["temperatura"]

    c1, c2, c3 = st.columns(3)
    c1.metric("Temperatura actual", f"{ultima['temperatura']} °C",
              delta=f"{round(ultima['temperatura'] - anterior, 2)} °C")
    c2.metric("Estado", f"{COLORES[ultima['estado']]} {ultima['estado']}")
    c3.metric("Lecturas fuera de rango", int((df["estado"] != "OK").sum()))

    if ultima["estado"] == "CRITICO":
        st.error("⚠️ Temperatura crítica: riesgo de perder las vacunas.")
    elif ultima["estado"] == "ALERTA":
        st.warning("Temperatura fuera del rango permitido.")

    grafico = df.set_index("timestamp")[["temperatura"]].copy()
    grafico["límite mínimo"] = config.TEMP_MIN
    grafico["límite máximo"] = config.TEMP_MAX
    st.subheader("Temperatura en el tiempo")
    st.line_chart(grafico)

    st.subheader("Últimas lecturas")
    st.dataframe(df.tail(10).iloc[::-1][["timestamp", "temperatura", "humedad", "estado"]],
                 hide_index=True, use_container_width=True)

    st.subheader("Análisis con IA")
    if st.button("🤖 Analizar con IA"):
        with st.spinner("Consultando al asistente..."):
            try:
                st.session_state["analisis"] = ai_assistant.analizar(lecturas)
            except Exception as error:  # error de red, clave inválida, etc.
                st.session_state["analisis"] = f"No se pudo obtener el análisis: {error}"
    if "analisis" in st.session_state:
        st.text(st.session_state["analisis"])

if auto:
    time.sleep(5)
    st.rerun()

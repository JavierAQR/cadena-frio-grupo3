"""Configuración central del proyecto (se lee de variables de entorno)."""
import os

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "posta/camara1/temperatura")

DB_PATH = os.getenv("DB_PATH", "data/lecturas.db")

# Rango de la cadena de frío de vacunas: 2 °C a 8 °C
TEMP_MIN = float(os.getenv("TEMP_MIN", "2.0"))
TEMP_MAX = float(os.getenv("TEMP_MAX", "8.0"))
# Margen a partir del cual la situación se considera crítica
MARGEN_CRITICO = float(os.getenv("MARGEN_CRITICO", "2.0"))

# Segundos entre lecturas del sensor simulado
INTERVALO_S = float(os.getenv("INTERVALO_S", "5"))

# IA (la clave NUNCA se escribe en el código)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
# Vacío = API de OpenAI. Para Gemini (formato compatible con OpenAI):
# https://generativelanguage.googleapis.com/v1beta/openai/
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "") or None

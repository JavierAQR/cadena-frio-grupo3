# Monitoreo de cadena de frío de vacunas (Grupo 3)

Prototipo que integra **IoT (MQTT)**, **IA generativa (API de OpenAI)**, **contenedores (Docker)**,
**CI/CD (GitHub Actions)** y una **interfaz web (Streamlit)**.

Un sensor simulado de temperatura publica lecturas por MQTT. Un colector las clasifica
(OK / ALERTA / CRÍTICO según el rango 2 °C – 8 °C) y las guarda en SQLite. El dashboard muestra
la temperatura en tiempo real y un botón envía un resumen a OpenAI para recibir el estado,
la posible causa y las acciones recomendadas.

```
Sensor simulado -> Broker MQTT (Mosquitto) -> Colector -> SQLite -> Dashboard (Streamlit) -> OpenAI API
```

## Estructura

| Ruta | Contenido |
|---|---|
| `app/sensor_simulator.py` | Sensor simulado (modo normal y modo falla) |
| `app/collector.py` | Suscriptor MQTT: valida, clasifica y guarda |
| `app/alerts.py` | Reglas OK / ALERTA / CRÍTICO |
| `app/storage.py` | Base de datos SQLite |
| `app/ai_assistant.py` | Prompt y llamada a la API de OpenAI |
| `app/dashboard.py` | Interfaz web con Streamlit |
| `tests/` | Pruebas automáticas (pytest) |
| `Dockerfile`, `docker-compose.yml` | Contenedores (broker, sensor, colector, dashboard) |
| `.github/workflows/ci.yml` | Pipeline CI/CD |

## Cómo ejecutarlo

Requisito: Docker Desktop abierto.

1. Copia `.env.example` como `.env` y completa la Opción A (OpenAI) o la Opción B (Gemini, con su
   formato compatible con OpenAI). Opcional: sin clave el botón responde en "modo sin IA",
   indicado claramente en pantalla.
2. En una terminal, dentro de esta carpeta:
   ```
   docker compose up --build
   ```
3. Abre http://localhost:8501 (el dashboard se actualiza solo cada 5 segundos).

### Simular una falla de energía (para la demo)

En otra terminal:
```
docker compose stop sensor
docker compose run --rm sensor python -m app.sensor_simulator --falla
```
En unos 40 segundos la temperatura sube, el estado pasa a ALERTA y luego a CRÍTICO.
Pulsa **Analizar con IA** para ver la recomendación.

Para volver al funcionamiento normal: `Ctrl+C` y `docker compose start sensor`.

## Pruebas

```
pip install -r requirements.txt
python -m pytest
```

## CI/CD

Cada `push` a GitHub ejecuta el workflow `CI`: instala dependencias, corre las pruebas,
valida `docker-compose.yml`, construye la imagen y, en la rama `main`, la publica en
GitHub Container Registry.

## Seguridad

La clave de OpenAI se lee de la variable de entorno `OPENAI_API_KEY`. El archivo `.env` está
en `.gitignore` y **no debe subirse** al repositorio ni al ZIP.

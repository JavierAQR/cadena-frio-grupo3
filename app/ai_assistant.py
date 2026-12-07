"""Asistente con IA generativa (API de OpenAI) para interpretar las lecturas."""
from statistics import mean

from app import config

SYSTEM_PROMPT = (
    "Eres un asistente de cadena de frío para una posta médica en Perú. "
    "Las vacunas deben conservarse entre {tmin} °C y {tmax} °C. "
    "Analizas SOLO los datos que se te entregan; no inventes valores. "
    "Responde en español, claro y breve, con exactamente este formato:\n"
    "Estado: (una frase)\n"
    "Posible causa: (una frase)\n"
    "Acciones recomendadas: (máximo 3 viñetas con '-')"
)


def resumir(lecturas: list) -> dict:
    """Calcula las estadísticas que se envían a la IA (no se envía todo el historial)."""
    if not lecturas:
        raise ValueError("No hay lecturas para analizar")
    temps = [l["temperatura"] for l in lecturas]
    fuera = [l for l in lecturas if l["estado"] != "OK"]
    return {
        "n": len(lecturas),
        "minima": round(min(temps), 2),
        "maxima": round(max(temps), 2),
        "promedio": round(mean(temps), 2),
        "ultima": temps[-1],
        "fuera_de_rango": len(fuera),
        "estado_actual": lecturas[-1]["estado"],
        "tendencia": round(temps[-1] - temps[0], 2),
    }


def construir_prompt(resumen: dict) -> str:
    return (
        f"Últimas {resumen['n']} lecturas de la cámara de vacunas:\n"
        f"- Temperatura mínima: {resumen['minima']} °C\n"
        f"- Temperatura máxima: {resumen['maxima']} °C\n"
        f"- Promedio: {resumen['promedio']} °C\n"
        f"- Última lectura: {resumen['ultima']} °C (estado: {resumen['estado_actual']})\n"
        f"- Lecturas fuera del rango: {resumen['fuera_de_rango']}\n"
        f"- Cambio desde la primera lectura: {resumen['tendencia']} °C\n"
        "Evalúa la situación."
    )


def respuesta_sin_ia(resumen: dict) -> str:
    """Respaldo cuando no hay clave de API. Se indica claramente que NO usa IA."""
    if resumen["estado_actual"] == "OK":
        cuerpo = "Estado: la cámara está dentro del rango.\nAcciones recomendadas:\n- Continuar el monitoreo."
    else:
        cuerpo = (
            "Estado: la temperatura está fuera del rango permitido.\n"
            "Acciones recomendadas:\n- Revisar la energía y la puerta de la cámara.\n"
            "- Verificar con un termómetro de respaldo.\n- Avisar al responsable de vacunas."
        )
    return "[Modo sin IA: no hay clave de OpenAI configurada]\n" + cuerpo


def analizar(lecturas: list, cliente=None) -> str:
    """Envía el resumen a OpenAI y devuelve el análisis en texto.

    `cliente` permite inyectar un cliente falso en las pruebas.
    """
    resumen = resumir(lecturas)
    if cliente is None:
        if not config.OPENAI_API_KEY:
            return respuesta_sin_ia(resumen)
        from openai import OpenAI
        cliente = OpenAI(api_key=config.OPENAI_API_KEY,
                         base_url=config.OPENAI_BASE_URL)

    respuesta = cliente.chat.completions.create(
        model=config.OPENAI_MODEL,
        temperature=0.2,
        max_tokens=1000,  # margen: algunos modelos "piensan" antes de responder
        messages=[
            {"role": "system",
             "content": SYSTEM_PROMPT.format(tmin=config.TEMP_MIN, tmax=config.TEMP_MAX)},
            {"role": "user", "content": construir_prompt(resumen)},
        ],
    )
    return respuesta.choices[0].message.content.strip()

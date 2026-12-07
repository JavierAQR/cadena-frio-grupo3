"""Sensor simulado: publica lecturas de temperatura por MQTT.

Uso:
    python -m app.sensor_simulator            # funcionamiento normal
    python -m app.sensor_simulator --falla    # simula corte de energía (la temperatura sube)
"""
import argparse
import json
import random
import time
from datetime import datetime

import paho.mqtt.client as mqtt

from app import config


def siguiente_lectura(anterior: float, falla: bool = False, rng=random) -> float:
    """Calcula la siguiente temperatura.

    Funcionamiento normal: oscila alrededor de 5 °C.
    Con falla: la temperatura sube de forma sostenida (cámara sin energía).
    """
    if falla:
        return round(anterior + rng.uniform(0.3, 0.9), 2)
    # tiende a volver hacia 5 °C con ruido pequeño
    ajuste = (5.0 - anterior) * 0.2
    return round(anterior + ajuste + rng.uniform(-0.3, 0.3), 2)


def crear_mensaje(sensor_id: str, temperatura: float, rng=random) -> dict:
    return {
        "sensor_id": sensor_id,
        "temperatura": temperatura,
        "humedad": round(rng.uniform(40, 60), 1),
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--falla", action="store_true",
                        help="simula un corte de energía")
    parser.add_argument("--sensor-id", default="camara-vacunas-01")
    args = parser.parse_args()

    cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    cliente.connect(config.MQTT_HOST, config.MQTT_PORT)
    cliente.loop_start()

    temperatura = 5.0
    print(f"Publicando en {config.MQTT_TOPIC} cada {config.INTERVALO_S} s "
          f"({'CON falla' if args.falla else 'normal'})")
    try:
        while True:
            temperatura = siguiente_lectura(temperatura, args.falla)
            mensaje = crear_mensaje(args.sensor_id, temperatura)
            cliente.publish(config.MQTT_TOPIC, json.dumps(mensaje))
            print("->", mensaje)
            time.sleep(config.INTERVALO_S)
    except KeyboardInterrupt:
        pass
    finally:
        cliente.loop_stop()
        cliente.disconnect()


if __name__ == "__main__":
    main()

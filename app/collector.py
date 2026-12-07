"""Colector: se suscribe al tópico MQTT, clasifica cada lectura y la guarda."""
import json

import paho.mqtt.client as mqtt

from app import alerts, config, storage


def procesar_mensaje(payload: bytes, db_path: str = None) -> dict:
    """Valida, clasifica y guarda un mensaje. Devuelve la lectura con su estado."""
    lectura = json.loads(payload)
    for campo in ("sensor_id", "temperatura", "timestamp"):
        if campo not in lectura:
            raise ValueError(f"Falta el campo '{campo}'")
    lectura["temperatura"] = float(lectura["temperatura"])
    estado = alerts.clasificar(lectura["temperatura"])
    storage.guardar(lectura, estado, db_path)
    lectura["estado"] = estado
    return lectura


def al_conectar(cliente, userdata, flags, reason_code, properties):
    print(f"Conectado al broker ({reason_code}). Suscrito a {config.MQTT_TOPIC}")
    cliente.subscribe(config.MQTT_TOPIC)


def al_recibir(cliente, userdata, msg):
    try:
        lectura = procesar_mensaje(msg.payload)
        print(f"{lectura['timestamp']}  {lectura['temperatura']} °C  [{lectura['estado']}]")
    except (ValueError, json.JSONDecodeError) as error:
        print("Mensaje descartado:", error)


def main() -> None:
    storage.iniciar()
    cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    cliente.on_connect = al_conectar
    cliente.on_message = al_recibir
    cliente.connect(config.MQTT_HOST, config.MQTT_PORT)
    cliente.loop_forever()


if __name__ == "__main__":
    main()

import json
import random

import pytest

from app import ai_assistant, alerts, collector, sensor_simulator, storage


# ---------- alertas ----------
@pytest.mark.parametrize("temp,esperado", [
    (5.0, "OK"), (2.0, "OK"), (8.0, "OK"),
    (8.5, "ALERTA"), (1.0, "ALERTA"),
    (10.0, "CRITICO"), (0.0, "CRITICO"), (15.0, "CRITICO"),
])
def test_clasificar(temp, esperado):
    assert alerts.clasificar(temp) == esperado


# ---------- simulador ----------
def test_simulador_normal_se_mantiene_en_rango():
    rng = random.Random(1)
    t = 5.0
    for _ in range(200):
        t = sensor_simulator.siguiente_lectura(t, rng=rng)
        assert 3.0 < t < 7.0


def test_simulador_con_falla_sube():
    rng = random.Random(1)
    t = 5.0
    for _ in range(20):
        t = sensor_simulator.siguiente_lectura(t, falla=True, rng=rng)
    assert t > 8.0


def test_mensaje_tiene_campos():
    m = sensor_simulator.crear_mensaje("s1", 5.2)
    assert {"sensor_id", "temperatura", "humedad", "timestamp"} <= m.keys()


# ---------- colector + almacenamiento ----------
def test_colector_guarda_y_clasifica(tmp_path):
    db = str(tmp_path / "t.db")
    payload = json.dumps({"sensor_id": "s1", "temperatura": 9.5,
                          "timestamp": "2026-12-06T10:00:00"}).encode()
    lectura = collector.procesar_mensaje(payload, db)
    assert lectura["estado"] == "ALERTA"
    filas = storage.ultimas(10, db)
    assert len(filas) == 1 and filas[0]["temperatura"] == 9.5


def test_colector_rechaza_mensaje_incompleto(tmp_path):
    with pytest.raises(ValueError):
        collector.procesar_mensaje(b'{"sensor_id": "s1"}', str(tmp_path / "t.db"))


# ---------- IA ----------
LECTURAS = [
    {"temperatura": 5.0, "estado": "OK"},
    {"temperatura": 8.6, "estado": "ALERTA"},
    {"temperatura": 10.4, "estado": "CRITICO"},
]


def test_resumen_y_prompt():
    r = ai_assistant.resumir(LECTURAS)
    assert r["maxima"] == 10.4 and r["fuera_de_rango"] == 2
    prompt = ai_assistant.construir_prompt(r)
    assert "10.4" in prompt and "CRITICO" in prompt


def test_sin_clave_usa_respaldo_indicado(monkeypatch):
    monkeypatch.setattr("app.config.OPENAI_API_KEY", "")
    texto = ai_assistant.analizar(LECTURAS)
    assert "Modo sin IA" in texto


def test_analizar_con_cliente_falso():
    class Msg:  content = "  Estado: crítico  "
    class Choice:  message = Msg()
    class Resp:  choices = [Choice()]
    class Completions:
        def create(self, **kw):
            assert kw["messages"][0]["role"] == "system"
            return Resp()
    class Chat:  completions = Completions()
    class Falso:  chat = Chat()

    assert ai_assistant.analizar(LECTURAS, cliente=Falso()) == "Estado: crítico"

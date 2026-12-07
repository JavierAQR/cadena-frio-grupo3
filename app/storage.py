"""Almacenamiento de lecturas en SQLite."""
import os
import sqlite3
from contextlib import closing

from app import config


def _conectar(db_path: str = None) -> sqlite3.Connection:
    db_path = db_path or config.DB_PATH
    carpeta = os.path.dirname(db_path)
    if carpeta:
        os.makedirs(carpeta, exist_ok=True)
    return sqlite3.connect(db_path)


def iniciar(db_path: str = None) -> None:
    with closing(_conectar(db_path)) as con:
        con.execute(
            """CREATE TABLE IF NOT EXISTS lecturas (
                   id INTEGER PRIMARY KEY AUTOINCREMENT,
                   sensor_id TEXT NOT NULL,
                   temperatura REAL NOT NULL,
                   humedad REAL,
                   estado TEXT NOT NULL,
                   timestamp TEXT NOT NULL
               )"""
        )
        con.commit()


def guardar(lectura: dict, estado: str, db_path: str = None) -> None:
    iniciar(db_path)
    with closing(_conectar(db_path)) as con:
        con.execute(
            "INSERT INTO lecturas (sensor_id, temperatura, humedad, estado, timestamp) "
            "VALUES (?, ?, ?, ?, ?)",
            (lectura["sensor_id"], lectura["temperatura"],
             lectura.get("humedad"), estado, lectura["timestamp"]),
        )
        con.commit()


def ultimas(n: int = 100, db_path: str = None) -> list:
    """Devuelve las últimas n lecturas (más antigua primero)."""
    iniciar(db_path)
    with closing(_conectar(db_path)) as con:
        con.row_factory = sqlite3.Row
        filas = con.execute(
            "SELECT * FROM lecturas ORDER BY id DESC LIMIT ?", (n,)
        ).fetchall()
    return [dict(f) for f in reversed(filas)]

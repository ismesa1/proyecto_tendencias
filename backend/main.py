"""
Backend del monitor de cuarto de servidores.

- Se suscribe al tópico MQTT y guarda cada lectura en PostgreSQL.
- Si la temperatura pasa del límite, registra una alerta.
- Expone una API REST para el dashboard (documentación en /docs).
"""

import json
import os
import time
from contextlib import asynccontextmanager

import paho.mqtt.client as mqtt
import psycopg2
from psycopg2.extras import RealDictCursor
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# ---------- Configuración (viene de docker-compose.yml) ----------
DB = {
    "host": os.getenv("DB_HOST", "localhost"),
    "dbname": os.getenv("DB_NAME", "monitor"),
    "user": os.getenv("DB_USER", "monitor"),
    "password": os.getenv("DB_PASSWORD", "monitor123"),
}
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "sala/servidores/clima")
LIMITE_TEMP = float(os.getenv("LIMITE_TEMP", "30"))


# ---------- Base de datos ----------
def consultar(sql, params=None):
    """Ejecuta un SELECT y devuelve una lista de diccionarios."""
    conn = psycopg2.connect(**DB)
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params)
            return cur.fetchall()
    finally:
        conn.close()


def guardar_lectura(temp, hum, pres=None):
    """Guarda una lectura y, si pasa el límite, una alerta."""
    conn = psycopg2.connect(**DB)
    try:
        with conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO lecturas (temperatura, humedad, presion) VALUES (%s, %s, %s)",
                (temp, hum, pres),
            )
            if temp > LIMITE_TEMP:
                cur.execute(
                    "INSERT INTO alertas (temperatura, mensaje) VALUES (%s, %s)",
                    (temp, f"Temperatura alta: {temp} °C (límite {LIMITE_TEMP} °C)"),
                )
                print(f"ALERTA: {temp} °C")
    finally:
        conn.close()


# ---------- MQTT ----------
def al_conectar(client, userdata, flags, reason_code, properties):
    print(f"Conectado a MQTT ({reason_code}), suscrito a {MQTT_TOPIC}")
    client.subscribe(MQTT_TOPIC)


def al_recibir(client, userdata, msg):
    try:
        datos = json.loads(msg.payload)
        temp = float(datos["temp"])
        hum = float(datos["hum"])
        pres = float(datos["pres"]) if datos.get("pres") is not None else None
        guardar_lectura(temp, hum, pres)
        print(f"Lectura guardada: {temp} °C, {hum} %, {pres} hPa")
    except Exception as e:
        print(f"Mensaje ignorado ({e}): {msg.payload!r}")


def iniciar_mqtt():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = al_conectar
    client.on_message = al_recibir
    # El broker puede tardar unos segundos en arrancar: reintentar
    for intento in range(30):
        try:
            client.connect(MQTT_HOST, 1883, keepalive=60)
            break
        except OSError:
            print(f"Esperando al broker MQTT... ({intento + 1})")
            time.sleep(2)
    client.loop_start()  # escucha en segundo plano
    return client


@asynccontextmanager
async def ciclo_de_vida(app):
    client = iniciar_mqtt()
    yield
    client.loop_stop()
    client.disconnect()


# ---------- API ----------
app = FastAPI(title="Monitor de cuarto de servidores", lifespan=ciclo_de_vida)

# Permite que el dashboard (otro puerto) consulte la API
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


@app.get("/")
def estado():
    return {"estado": "ok", "topico": MQTT_TOPIC, "limite_temp": LIMITE_TEMP}


@app.get("/lecturas")
def lecturas(limite: int = 50):
    """Últimas lecturas, de la más reciente a la más antigua."""
    return consultar("SELECT * FROM lecturas ORDER BY fecha DESC LIMIT %s", (limite,))


@app.get("/lecturas/ultima")
def ultima_lectura():
    filas = consultar("SELECT * FROM lecturas ORDER BY fecha DESC LIMIT 1")
    return filas[0] if filas else None


@app.get("/alertas")
def alertas(limite: int = 20):
    return consultar("SELECT * FROM alertas ORDER BY fecha DESC LIMIT %s", (limite,))

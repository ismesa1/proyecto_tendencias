"""
Simulador del sensor (plan B sin hardware).

Publica cada 5 segundos una lectura aleatoria en el mismo tópico que el ESP32.
De vez en cuando manda una temperatura mayor a 30 °C para probar la alerta.

Uso:
    pip install paho-mqtt
    python simulador.py                 # broker en este computador
    python simulador.py 192.168.1.50    # broker en otro computador
"""

import json
import random
import sys
import time

import paho.mqtt.client as mqtt

BROKER = sys.argv[1] if len(sys.argv) > 1 else "localhost"
TOPICO = "sala/servidores/clima"

cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
cliente.connect(BROKER, 1883)
cliente.loop_start()
print(f"Publicando en {BROKER}:{TOPICO} (Ctrl+C para salir)")

try:
    while True:
        if random.random() < 0.15:          # 15 % de las veces: calor
            temp = round(random.uniform(31, 35), 1)
        else:
            temp = round(random.uniform(22, 28), 1)
        hum = round(random.uniform(40, 70), 1)
        pres = round(random.uniform(748, 754), 1)   # hPa, aprox. en Bogotá

        mensaje = json.dumps({"temp": temp, "hum": hum, "pres": pres})
        cliente.publish(TOPICO, mensaje)
        print("Enviado:", mensaje)
        time.sleep(5)
except KeyboardInterrupt:
    print("\nSimulador detenido")
finally:
    cliente.loop_stop()
    cliente.disconnect()

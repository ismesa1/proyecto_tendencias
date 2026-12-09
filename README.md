# Monitor de cuarto de servidores (IoT + Docker)

Proyecto final de Tendencias en ASI 2026-2.

Integrantes: David Reyes Ospina, Manuel Jose Restrepo Quintero e Isabela Mesa Valencia.

Un ESP32 con un sensor DHT11 y un BMP180 mide temperatura, humedad y presión atmosférica cada 5 segundos y las publica por MQTT. Un backend en Docker las guarda en PostgreSQL, las muestra en un dashboard en tiempo real y registra una alerta si la temperatura pasa de 30 °C.

## Arquitectura

![Diagrama de bloques](docs/diagrama_bloques.png)

```
ESP32 + DHT11 + BMP180 ──MQTT──> Mosquitto ──> Backend (FastAPI) ──> PostgreSQL
 (o simulador.py)                          │
                                           └── API REST ──> Dashboard (Nginx + Chart.js)
```

| Servicio | Tecnología | Puerto |
| --- | --- | --- |
| Broker | Mosquitto | 1883 |
| Backend | Python + FastAPI + paho-mqtt | 8000 |
| Base de datos | PostgreSQL | 5432 |
| Frontend | HTML + JavaScript + Chart.js en Nginx | 8080 |

- Tópico MQTT: `sala/servidores/clima`
- Mensaje: `{"temp": 24.5, "hum": 60, "pres": 751.2}` (la presión es opcional)
- Endpoints: `GET /lecturas`, `GET /lecturas/ultima`, `GET /alertas`

## Estructura

```
├── docker-compose.yml     ← levanta los 4 servicios
├── mosquitto/             ← configuración del broker
├── db/init.sql            ← tablas lecturas y alertas
├── backend/               ← FastAPI (Persona 2)
├── frontend/index.html    ← dashboard (Persona 3)
├── esp32/sensor_clima/    ← código del ESP32 (Persona 1)
├── simulador/             ← sensor simulado en Python (Persona 1)
└── docs/                  ← informe, diagrama y guion del video (Persona 3)
```

## Documentación

- [Informe en Word](docs/informe.docx): es la versión que se edita. Para exportar el PDF: en Word, Archivo → Exportar → Crear PDF, y guardarlo como `docs/informe.pdf`. Antes, clic derecho sobre el índice → Actualizar campos.
- [Informe en PDF](docs/informe.pdf): la versión para entregar.
- [Diagrama de bloques](docs/diagrama_bloques.svg)
- [Guion del video de la demo](docs/guion_video.md)

## Cómo correrlo

Requisito: Docker Desktop abierto.

```bash
docker compose up -d --build
docker compose ps          # deben aparecer los 4 contenedores
```

- Dashboard: http://localhost:8080
- API y su documentación: http://localhost:8000/docs

Para ver los mensajes que llegan al broker:

```bash
docker compose exec mosquitto mosquitto_sub -t sala/servidores/clima -v
```

Para apagar todo: `docker compose down` (agregar `-v` borra también los datos guardados).

## Probar sin hardware (simulador)

```bash
cd simulador
pip install -r requirements.txt
python simulador.py
```

Para ver solo el dashboard, sin backend ni Docker, abrir `frontend/index.html?demo` (o http://localhost:8080/?demo): muestra datos de ejemplo generados en el navegador.

## Sensor real (ESP32)

1. En el Arduino IDE, instalar la placa **esp32 (Espressif)** y las librerías **PubSubClient**, **DHT sensor library** (Adafruit), **Adafruit Unified Sensor** y **Adafruit BMP085 Library** (sirve para el BMP180). También se puede compilar con PlatformIO (`esp32/platformio.ini`), que instala las librerías solo.
2. Conectar el DHT11 (VCC a 3V3, GND a GND, DATA a D4) y el BMP180 (VIN a D23, GND a GND, SDA a D21, SCL a D22). El programa pone el pin D23 en alto para alimentar el BMP180, así el 3V3 queda para el DHT11. En Bogotá la presión normal es de unos 750 hPa por la altura; no es un error.
3. En `esp32/sensor_clima/`, copiar `secrets.example.h` como `secrets.h` y poner el nombre y la clave del hotspot y la IP del computador que corre Docker (en Windows: `ipconfig`).
4. Elegir la placa **ESP32 Dev Module** y subir `sensor_clima.ino`. Si se queda en "Connecting...", mantener presionado BOOT.
5. En el Monitor Serie (115200 baudios) debe aparecer `Enviado: {...}` cada 5 segundos.

## Red para la demo

- Un celular o computador comparte internet (hotspot). El ESP32 y el computador con Docker se conectan a esa misma red. El ESP32 solo funciona en redes de 2.4 GHz.
- **Windows bloquea por defecto las conexiones entrantes.** Si el ESP32 no se conecta a MQTT (estado -2), permitir el puerto 1883 en el firewall. En PowerShell como administrador:

  ```powershell
  New-NetFirewallRule -DisplayName "MQTT 1883" -Direction Inbound -Protocol TCP -LocalPort 1883 -Action Allow
  ```

## Probar la alerta

Calentar el sensor con la mano o un secador hasta pasar 30 °C. El dashboard muestra un aviso rojo, la alerta queda en `GET /alertas` y se prende el LED azul del ESP32.

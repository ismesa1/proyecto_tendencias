# Guion del video de la demo

Video de respaldo (plan B de la sustentación). Duración objetivo: **3 a 4 minutos**.
Grabar la pantalla con OBS o con la Barra de juegos de Windows (`Win + Alt + R`), y el montaje con el celular.

## Antes de grabar

- [ ] Hotspot encendido; el ESP32 y el computador conectados a él (el ESP32 solo funciona en 2.4 GHz)
- [ ] Docker Desktop abierto y `docker compose up -d --build` corriendo; `docker compose ps` muestra 4 contenedores
- [ ] Puerto 1883 permitido en el firewall de Windows
- [ ] ESP32 con `secrets.h` configurado y el Monitor Serie abierto a 115200 baudios
- [ ] Opcional: `docker compose down -v` y volver a levantar, para que el historial empiece limpio
- [ ] Secador o la mano lista para calentar el sensor
- [ ] Pestañas abiertas: http://localhost:8080 (dashboard) y http://localhost:8000/docs (API)

## Escenas

| # | Tiempo | Qué se ve | Qué se dice |
|---|--------|-----------|-------------|
| 1 | 0:00–0:20 | Portada del informe o el título del dashboard | "Este es nuestro monitor de cuarto de servidores: un ESP32 mide temperatura, humedad y presión, y avisa si la sala pasa de 30 °C." |
| 2 | 0:20–0:50 | `docs/diagrama_bloques.png` | Recorrido de un dato: ESP32 → MQTT (Mosquitto) → backend FastAPI → PostgreSQL → dashboard. Mencionar que los 4 servicios corren en Docker. |
| 3 | 0:50–1:15 | Video con el celular del montaje: ESP32, DHT11 y BMP180 | "El DHT11 va al pin D4, el BMP180 por I²C a D21 y D22, y el LED azul de la placa es la alerta local." |
| 4 | 1:15–1:35 | Terminal: `docker compose ps` | "Con un solo comando se levantan el broker, la base de datos, el backend y el dashboard." |
| 5 | 1:35–1:55 | Monitor Serie del ESP32 mostrando `Enviado: {...}` y, en otra terminal, `docker compose exec mosquitto mosquitto_sub -t sala/servidores/clima -v` | "Cada 5 segundos el ESP32 publica un JSON en el tópico `sala/servidores/clima`, y aquí vemos que llega al broker." |
| 6 | 1:55–2:20 | Dashboard en http://localhost:8080 | Mostrar las tarjetas de temperatura, humedad y presión, la gráfica en vivo y que la hora de la última lectura avanza. |
| 7 | 2:20–3:00 | Calentar el sensor (pantalla dividida o cambiando entre celular y pantalla) | Cuando pasa de 30 °C: el aviso rojo aparece en el dashboard, la fila aparece en "Alertas recientes" y se prende el LED azul del ESP32. **Esta es la escena más importante.** |
| 8 | 3:00–3:20 | http://localhost:8000/docs → `GET /alertas` → *Try it out* | "La alerta quedó guardada en PostgreSQL y se puede consultar por la API." |
| 9 | 3:20–3:40 | Terminal con `python simulador.py` (opcional) | "Si el sensor o el WiFi fallan, el simulador publica en el mismo tópico y el sistema sigue funcionando." |
| 10 | 3:40–3:50 | Repositorio en GitHub | "El código está en github.com/ismesa1/proyecto_tendencias." |

## Después de grabar

- Subir el video (YouTube como *no listado*, o Google Drive con acceso por enlace) y poner el enlace en
  `docs/informe.docx` (recuadro "PENDIENTE: enlace al video", sección 4.7). Luego exportar de nuevo el PDF desde Word.
- Tener una copia del video descargada en el computador de la sustentación por si no hay internet.
- Antes de apagar Docker, sacar los datos para la sección 4.6 del informe (tabla de resultados) y para el
  análisis de resultados de las conclusiones. Anotar cuánto duró la prueba y cuántos segundos tardó en aparecer el aviso rojo:

  ```powershell
  docker compose exec db psql -U monitor -d monitor -c "SELECT count(*), min(fecha), max(fecha), min(temperatura), round(avg(temperatura)::numeric,1), max(temperatura), min(humedad), max(humedad), round(avg(presion)::numeric,1) FROM lecturas;"
  docker compose exec db psql -U monitor -d monitor -c "SELECT count(*) FROM alertas;"
  ```

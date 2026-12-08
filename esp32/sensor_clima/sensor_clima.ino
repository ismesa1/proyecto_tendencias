/*
  Sensor del monitor de cuarto de servidores
  ESP32 + DHT11 -> publica {"temp": 24.5, "hum": 60} por MQTT cada 5 segundos

  Librerías (Gestor de bibliotecas del Arduino IDE):
    - PubSubClient (Nick O'Leary)
    - DHT sensor library (Adafruit)
  Placa: ESP32 Dev Module

  Conexión del DHT11:  VCC -> 3V3   GND -> GND   DATA -> D4
*/

#include <WiFi.h>
#include <PubSubClient.h>
#include <DHT.h>
#include "secrets.h"   // WIFI_SSID, WIFI_PASS, MQTT_SERVER

#define PIN_DHT    4
#define TIPO_DHT   DHT11
#define PIN_LED    2       // LED azul de la placa: se prende si hay alerta
#define LIMITE     30.0

const char* TOPICO = "sala/servidores/clima";

DHT dht(PIN_DHT, TIPO_DHT);
WiFiClient wifi;
PubSubClient mqtt(wifi);
unsigned long ultimoEnvio = 0;

void conectarWiFi() {
  Serial.print("Conectando a WiFi");
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.print("\nWiFi conectado, IP: ");
  Serial.println(WiFi.localIP());
}

void conectarMQTT() {
  while (!mqtt.connected()) {
    Serial.print("Conectando a MQTT... ");
    String id = "esp32-clima-" + String((uint32_t)ESP.getEfuseMac(), HEX);
    if (mqtt.connect(id.c_str())) {
      Serial.println("listo");
    } else {
      Serial.print("falló (estado ");
      Serial.print(mqtt.state());
      Serial.println("), reintento en 3 s");
      delay(3000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_LED, OUTPUT);
  dht.begin();
  conectarWiFi();
  mqtt.setServer(MQTT_SERVER, 1883);
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) conectarWiFi();
  if (!mqtt.connected()) conectarMQTT();
  mqtt.loop();

  if (millis() - ultimoEnvio >= 5000) {
    ultimoEnvio = millis();

    float temp = dht.readTemperature();
    float hum  = dht.readHumidity();
    if (isnan(temp) || isnan(hum)) {
      Serial.println("Error leyendo el DHT11 (revisen la conexión)");
      return;
    }

    char mensaje[64];
    snprintf(mensaje, sizeof(mensaje), "{\"temp\": %.1f, \"hum\": %.1f}", temp, hum);
    mqtt.publish(TOPICO, mensaje);
    Serial.print("Enviado: ");
    Serial.println(mensaje);

    digitalWrite(PIN_LED, temp > LIMITE ? HIGH : LOW);
  }
}

// 1. Copien este archivo con el nombre secrets.h (en esta misma carpeta)
// 2. Llenen sus datos. secrets.h NO se sube a GitHub (está en .gitignore)

#define WIFI_SSID   "NOMBRE_DEL_HOTSPOT"
#define WIFI_PASS   "CLAVE_DEL_HOTSPOT"

// IP del computador que corre Docker (en Windows: comando ipconfig)
#define MQTT_SERVER "192.168.1.50"

#define PIN_BMP_VCC 23     // alimenta el BMP180 (consume menos de 1 mA)
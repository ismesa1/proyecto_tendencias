-- Se ejecuta solo la primera vez que se crea la base de datos

CREATE TABLE IF NOT EXISTS lecturas (
    id          SERIAL PRIMARY KEY,
    fecha       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    temperatura REAL NOT NULL,
    humedad     REAL NOT NULL,
    presion     REAL            -- hPa (BMP180); puede venir vacía
);

CREATE TABLE IF NOT EXISTS alertas (
    id          SERIAL PRIMARY KEY,
    fecha       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    temperatura REAL NOT NULL,
    mensaje     TEXT NOT NULL
);

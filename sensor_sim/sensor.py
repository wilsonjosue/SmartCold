"""
===========================================================================
 SmartCold IoT — Simulador de Sensor de Temperatura
 SmartCold Logistics S.A.C.
===========================================================================

 Simula un sensor de temperatura en un camión refrigerado utilizando
 un algoritmo de Random Walk gaussiano para generar datos realistas.

 Variables de entorno:
   MQTT_BROKER        Host del broker MQTT (default: mosquitto)
   MQTT_PORT          Puerto del broker (default: 1883)
   MQTT_TOPIC         Topic MQTT de publicación
   SENSOR_ID          Identificador del sensor
   LOCATION           Ubicación del sensor
   INTERVAL_SECONDS   Intervalo entre lecturas (default: 3)
"""

import os
import sys
import json
import time
import random
import signal
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

# ═══════════════════════════════════════════════════════════════════════════
# Configuración desde variables de entorno
# ═══════════════════════════════════════════════════════════════════════════
MQTT_BROKER = os.getenv("MQTT_BROKER", "mosquitto")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "v1/logistics/truck01/temperature")
SENSOR_ID = os.getenv("SENSOR_ID", "truck01_temp")
LOCATION = os.getenv("LOCATION", "Camion Refrigerado 01")
INTERVAL = int(os.getenv("INTERVAL_SECONDS", "3"))

# ── Parámetros del Random Walk ────────────────────────────────────────────
TEMP_INITIAL = 5.0       # Temperatura inicial (centro del rango normal)
TEMP_MIN = -5.0          # Límite inferior absoluto
TEMP_MAX = 15.0          # Límite superior absoluto
STEP_SIGMA = 0.3         # Desviación estándar del paso gaussiano
ANOMALY_PROB = 0.05      # Probabilidad de anomalía (5%)
ANOMALY_MAGNITUDE = 3.0  # Magnitud del salto anómalo (°C)

# ── Umbrales de negocio ───────────────────────────────────────────────────
THRESHOLD_LOW = 2.0      # °C mínimo aceptable
THRESHOLD_HIGH = 8.0     # °C máximo aceptable

# ═══════════════════════════════════════════════════════════════════════════
# Estado global
# ═══════════════════════════════════════════════════════════════════════════
current_temp = TEMP_INITIAL
running = True


def signal_handler(sig, frame):
    """Manejo graceful de señales de terminación."""
    global running
    print(f"\n⏹️  Señal {sig} recibida. Deteniendo simulador...")
    running = False


signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)


# ═══════════════════════════════════════════════════════════════════════════
# Lógica del Sensor
# ═══════════════════════════════════════════════════════════════════════════
def generate_temperature() -> float:
    """
    Genera la siguiente lectura de temperatura usando Random Walk.
    
    - Paso normal: variación gaussiana con σ = 0.3°C
    - Anomalía (5% prob.): salto brusco de ±3°C (simula falla de frío)
    - Clamp al rango [TEMP_MIN, TEMP_MAX]
    """
    global current_temp

    if random.random() < ANOMALY_PROB:
        # ── Anomalía: simula una falla en el sistema de refrigeración ──
        direction = random.choice([-1, 1])
        delta = direction * ANOMALY_MAGNITUDE * random.uniform(0.8, 1.2)
        current_temp += delta
        print(f"⚠️  ANOMALÍA INYECTADA: delta={delta:+.2f}°C")
    else:
        # ── Paso normal del Random Walk ──
        delta = random.gauss(0, STEP_SIGMA)
        current_temp += delta

    # Clamp al rango físicamente razonable
    current_temp = max(TEMP_MIN, min(TEMP_MAX, current_temp))
    return round(current_temp, 2)


def classify_status(temp: float) -> str:
    """Clasifica la temperatura según los umbrales de negocio."""
    if THRESHOLD_LOW <= temp <= THRESHOLD_HIGH:
        return "NORMAL"
    return "ALERT"


def build_payload(temp: float) -> dict:
    """Construye el payload JSON del mensaje MQTT."""
    status = classify_status(temp)
    return {
        "sensor_id": SENSOR_ID,
        "location": LOCATION,
        "temperature": temp,
        "unit": "°C",
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# ═══════════════════════════════════════════════════════════════════════════
# Callbacks MQTT
# ═══════════════════════════════════════════════════════════════════════════
def on_connect(client, userdata, flags, reason_code, properties):
    """Callback al conectar con el broker."""
    if reason_code == 0:
        print(f"✅ Conectado al broker MQTT ({MQTT_BROKER}:{MQTT_PORT})")
        print(f"📡 Topic de publicación: {MQTT_TOPIC}")
        print(f"🌡️  Temperatura inicial: {current_temp}°C")
        print(f"⏱️  Intervalo: cada {INTERVAL} segundos")
        print(f"📊 Umbrales: [{THRESHOLD_LOW}°C - {THRESHOLD_HIGH}°C]")
        print("─" * 60)
    else:
        print(f"❌ Error de conexión: código {reason_code}")
        sys.exit(1)


def on_disconnect(client, userdata, flags, reason_code, properties):
    """Callback al desconectar del broker."""
    if reason_code != 0:
        print(f"⚠️  Desconexión inesperada (código {reason_code}). Reconectando...")


def on_publish(client, userdata, mid, reason_code, properties):
    """Callback al publicar un mensaje."""
    pass  # Logging se hace en el bucle principal


# ═══════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════
def main():
    """Punto de entrada del simulador."""
    global running

    print("=" * 60)
    print("  🧊 SmartCold IoT — Simulador de Sensor de Temperatura")
    print("  📦 SmartCold Logistics S.A.C.")
    print("=" * 60)

    # ── Crear cliente MQTT ──
    client = mqtt.Client(
        callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        client_id=f"sensor-{SENSOR_ID}",
        protocol=mqtt.MQTTv5
    )
    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_publish = on_publish

    # ── Conectar con reintentos ──
    max_retries = 10
    for attempt in range(1, max_retries + 1):
        try:
            print(f"🔌 Intentando conexión ({attempt}/{max_retries})...")
            client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
            client.loop_start()
            break
        except Exception as e:
            print(f"⏳ Broker no disponible: {e}. Reintentando en 3s...")
            time.sleep(3)
    else:
        print("❌ No se pudo conectar al broker tras todos los intentos.")
        sys.exit(1)

    # ── Dar tiempo a la conexión ──
    time.sleep(2)

    # ── Bucle principal de telemetría ──
    reading_count = 0
    try:
        while running:
            reading_count += 1
            temp = generate_temperature()
            payload = build_payload(temp)
            payload_json = json.dumps(payload, ensure_ascii=False)

            result = client.publish(MQTT_TOPIC, payload_json, qos=1)

            # Emoji según estado
            icon = "✅" if payload["status"] == "NORMAL" else "🚨"
            print(
                f"[{reading_count:04d}] {icon} "
                f"Temp: {temp:6.2f}°C | "
                f"Estado: {payload['status']:6s} | "
                f"MID: {result.mid}"
            )

            time.sleep(INTERVAL)

    except KeyboardInterrupt:
        print("\n⏹️  Simulador detenido por el usuario.")
    finally:
        client.loop_stop()
        client.disconnect()
        print("🔌 Desconectado del broker MQTT.")
        print(f"📊 Total de lecturas enviadas: {reading_count}")


if __name__ == "__main__":
    main()

# 🧊 SmartCold IoT — Sistema de Monitoreo de Cadena de Frío

> **SmartCold Logistics S.A.C.**  
> Solución IoT para monitoreo de temperatura en tiempo real en camiones refrigerados.

---

## 📐 Arquitectura

```
[ Sensor Virtual (Python) ] ---(MQTT/JSON)---> [ Broker Mosquitto ] ---(Suscripción)---> [ Node-RED ]
                                                      ↑                                       |
                                               [ MQTT Explorer ]                        [ Dashboard ]
                                             (verificación manual)                    (http://localhost:1880/ui)
```

| Capa | Componente | Tecnología |
|------|-----------|------------|
| **Percepción** | Sensor Virtual | Python 3.9 + paho-mqtt |
| **Transporte** | Broker MQTT | Eclipse Mosquitto 2.0 |
| **Aplicación** | Dashboard + Alertas | Node-RED + Dashboard UI |
| **Orquestación** | Contenedores | Docker Compose |

---

## 🚀 Inicio Rápido

### Prerrequisitos

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado y ejecutándose
- [MQTT Explorer](https://mqtt-explorer.com/) (opcional, para verificación manual)

### Levantar el proyecto

```bash
# Clonar el repositorio
git clone <url-del-repo>
cd smartcold-iot

# Levantar todos los servicios
docker compose up -d --build

# Ver logs en tiempo real
docker compose logs -f
```

### Acceder a los servicios

| Servicio | URL / Puerto | Descripción |
|----------|-------------|-------------|
| **Dashboard** | [http://localhost:1880/ui](http://localhost:1880/ui) | Panel de monitoreo |
| **Node-RED Editor** | [http://localhost:1880](http://localhost:1880) | Editor de flujos |
| **MQTT Broker** | `localhost:1883` | Conexión desde MQTT Explorer |

---

## 🌡️ Dashboard

El dashboard muestra:

- **Gauge (Medidor)**: Temperatura actual con colores por zona
  - 🔵 Azul: < 2°C (muy frío)
  - 🟢 Verde: 2°C - 8°C (normal)
  - 🔴 Rojo: > 8°C (muy caliente)
- **Gráfica histórica**: Últimas 100 lecturas con líneas de umbral
- **Estado del sistema**: Indicador NORMAL / ALERTA
- **Registro de alertas**: Tabla con historial de alertas

---

## 📡 Formato del Mensaje MQTT

**Topic:** `v1/logistics/truck01/temperature`

```json
{
  "sensor_id": "truck01_temp",
  "location": "Camion Refrigerado 01",
  "temperature": 5.23,
  "unit": "°C",
  "status": "NORMAL",
  "timestamp": "2026-06-03T03:10:00+00:00"
}
```

---

## 🧪 Verificación y Pruebas

### 1. Verificar que los contenedores están corriendo

```bash
docker compose ps
```

Los 3 servicios deben estar con estado `Up` / `healthy`.

### 2. Ver logs del sensor

```bash
docker compose logs -f sensor
```

Verás lecturas cada 3 segundos con temperatura y estado.

### 3. Ver logs del broker

```bash
docker compose logs mosquitto
```

### 4. Conectar MQTT Explorer

1. Abrir MQTT Explorer
2. Conectar a `localhost:1883`
3. Navegar al topic `v1/logistics/truck01/temperature`
4. Verificar los mensajes JSON en tiempo real

### 5. Abrir el Dashboard

Abrir [http://localhost:1880/ui](http://localhost:1880/ui) en el navegador.

### 6. Detener los servicios

```bash
docker compose down
```

---

## 📂 Estructura del Proyecto

```
smartcold-iot/
├── docker-compose.yml              # Orquestador de contenedores
├── mosquitto/
│   ├── config/
│   │   └── mosquitto.conf          # Configuración del broker MQTT
│   ├── data/                       # Persistencia de mensajes
│   └── log/                        # Logs del broker
├── node-red/
│   └── data/
│       ├── flows.json              # Flujos del dashboard y alertas
│       └── settings.js             # Configuración de Node-RED
└── sensor_sim/
    ├── Dockerfile                  # Imagen del simulador
    ├── sensor.py                   # Lógica del sensor (Random Walk)
    └── requirements.txt            # Dependencia: paho-mqtt
```

---

## ⚙️ Decisiones Técnicas

| Decisión | Justificación |
|----------|---------------|
| **Random Walk gaussiano** | Simula cambios graduales de temperatura, como un sistema real de refrigeración |
| **Anomalías al 5%** | Suficiente para demostrar alertas sin saturar el dashboard |
| **Topic jerárquico MQTT** | `v1/logistics/truck01/temperature` — escalable a múltiples camiones |
| **Acceso anónimo** | Simplifica la demo académica |
| **Intervalo 3 segundos** | Balance entre visualización fluida y carga del sistema |

---

## 📝 Licencia

Proyecto académico — SmartCold Logistics S.A.C.

# ===========================================================================
# SmartCold IoT — Simulador de Sensor de Temperatura
# ===========================================================================
FROM python:3.9-slim

LABEL maintainer="SmartCold Logistics S.A.C."
LABEL description="Sensor virtual de temperatura para cadena de frío"

WORKDIR /app

# Instalar dependencias primero (caché de Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código del simulador
COPY sensor.py .

# Ejecutar el simulador
CMD ["python", "-u", "sensor.py"]

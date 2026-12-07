# IoT Engine Anomaly Monitoring - backend / ML / dashboard image.
# The ESP32 firmware runs on hardware; this image is the host-side stack.
FROM python:3.11-slim

# libgomp1 is required at runtime by scikit-learn (OpenMP).
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first so the layer caches across code changes.
COPY requirements-backend.txt requirements-ml.txt requirements-dashboard.txt ./
RUN pip install --no-cache-dir \
    -r requirements-backend.txt \
    -r requirements-ml.txt \
    -r requirements-dashboard.txt

# Project code.
COPY . .

# Streamlit dashboard port.
EXPOSE 8501

# Default: run the dashboard (compose overrides this for the broker/tools).
CMD ["streamlit", "run", "dashboard/app.py", \
     "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]

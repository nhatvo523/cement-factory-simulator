FROM python:3.13.17-slim-bookworm
RUN pip install --no-cache-dir paho-mqtt==2.1.0
COPY docker/telemetry/bridge.py /app/bridge.py
COPY docker/telemetry/equipment-topics.json /app/equipment-topics.json
USER 10001:10001
CMD ["python", "-u", "/app/bridge.py"]

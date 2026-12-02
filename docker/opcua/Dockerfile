FROM python:3.13.17-slim-bookworm
RUN pip install --no-cache-dir paho-mqtt==2.1.0 asyncua==1.1.8
WORKDIR /app
COPY src/factory_sim/telemetry/opcua.py ./
COPY docker/telemetry/equipment-topics.json configs/operating_profiles/equipment_tags.json ./
USER 10001:10001
CMD ["python", "-u", "opcua.py"]

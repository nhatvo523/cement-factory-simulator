FROM python:3.13.17-slim-bookworm
RUN python -m pip install --no-cache-dir pymodbus==3.11.3
WORKDIR /app
COPY src/factory_sim/telemetry/modbus_tcp.py src/factory_sim/telemetry/live_snapshot.py ./factory_sim/telemetry/
COPY configs/operating_profiles/s7comm_zone1.json configs/operating_profiles/modbus_demo02_zone3_line1.json ./configs/operating_profiles/
USER 10001:10001
CMD ["python", "-u", "-m", "factory_sim.telemetry.modbus_tcp"]

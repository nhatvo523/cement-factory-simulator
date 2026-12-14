FROM python:3.13.17-slim-bookworm
RUN python -m pip install --no-cache-dir python-snap7==3.8.0
WORKDIR /app
COPY src/factory_sim/telemetry/s7comm.py src/factory_sim/telemetry/live_snapshot.py ./factory_sim/telemetry/
COPY configs/operating_profiles/s7comm_zone*.json ./
ENV S7COMM_MAPPING=/app/s7comm_zone1.json
USER 10001:10001
CMD ["python", "-u", "-m", "factory_sim.telemetry.s7comm"]

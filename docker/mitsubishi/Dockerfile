FROM python:3.13.17-slim-bookworm
RUN python -m pip install --no-cache-dir virtual-plc==0.12.0
WORKDIR /app
COPY src/factory_sim/telemetry/mitsubishi.py src/factory_sim/telemetry/live_snapshot.py ./factory_sim/telemetry/
COPY configs/operating_profiles/mc_zone2.json configs/operating_profiles/slmp_zone4.json ./
USER 10001:10001
CMD ["python", "-u", "-m", "factory_sim.telemetry.mitsubishi"]

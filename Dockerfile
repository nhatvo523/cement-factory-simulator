FROM python:3.13.17-slim-bookworm AS base

ENV PYTHONPATH=/app/src \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app
RUN groupadd --gid 10001 simulator \
    && useradd --uid 10001 --gid simulator --no-create-home simulator \
    && install -d -o simulator -g simulator /app/runs

COPY src/ ./src/
COPY configs/ ./configs/
COPY UI/ ./UI/
COPY Specification.md ./
USER simulator

FROM base AS test
COPY tests/ ./tests/
CMD ["python", "-m", "unittest", "discover", "-s", "tests", "-v"]

FROM base AS demo
COPY docker/explorer.py ./docker/explorer.py

EXPOSE 8000
VOLUME ["/app/runs"]
HEALTHCHECK --interval=15s --timeout=3s --start-period=5s \
    CMD ["python", "-c", "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/', timeout=2).close()"]
CMD ["python", "docker/explorer.py"]

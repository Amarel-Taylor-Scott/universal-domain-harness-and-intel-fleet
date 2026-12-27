FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

# Zero paid model calls. Optional Playwright browser layer for stream_08.
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir playwright && playwright install chromium --with-deps

COPY config/ /app/config/
COPY src/ /app/src/
COPY tests/ /app/tests/

RUN mkdir -p /app/state

ENTRYPOINT ["python3", "/app/src/spider_runner.py"]
CMD ["--lane", "stream_09_federated_search_investigator"]

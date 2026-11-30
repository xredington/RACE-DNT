# RACE voice console: OpenJarvis server + the race-dnt agents behind a team password.
# Build from the jarvis/ folder:  docker build -t race-voice .
FROM python:3.12-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends git curl && \
    rm -rf /var/lib/apt/lists/*

# OpenJarvis pinned to a tested commit, with the API server and cloud models.
RUN pip install --no-cache-dir \
    "openjarvis[server,inference-cloud] @ git+https://github.com/open-jarvis/openjarvis@ac4feda0e65def8d935758cc475bb44995b65ebb" \
    "httpx>=0.27" "python-multipart>=0.0.9"

WORKDIR /app
COPY skills/ skills/
COPY server/ server/

ENV PORT=10000 \
    MODEL=claude-sonnet-5-5 \
    RACE_SKILL_DIR=/app/skills/race-dnt
EXPOSE 10000
HEALTHCHECK CMD curl -fsS "http://127.0.0.1:${PORT}/health" || exit 1
CMD ["bash", "/app/server/start.sh"]

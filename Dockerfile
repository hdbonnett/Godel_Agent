FROM python:3.12-slim

# The agent writes and runs its own code, so it runs as an unprivileged user.
# It gets its own virtualenv so that it can still `pip install` packages.
RUN useradd --create-home agent
ENV VIRTUAL_ENV=/home/agent/venv PATH=/home/agent/venv/bin:$PATH PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN python -m venv "$VIRTUAL_ENV" && pip install --no-cache-dir -r requirements.txt \
    && chown -R agent:agent "$VIRTUAL_ENV"
COPY --chown=agent:agent . .
RUN mkdir -p /app/output && chown -R agent:agent /app
USER agent
ENV AGENT_DUMP_DIR=/app/output
CMD ["python", "src/main.py"]

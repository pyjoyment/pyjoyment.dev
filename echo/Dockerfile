FROM python:3.15.3-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_NO_DEV=1 UV_PYTHON_DOWNLOADS=0
WORKDIR /opt/app
COPY pyproject.toml uv.lock ./
RUN uv sync --no-install-project --locked

FROM python:3.15.3-slim
WORKDIR /opt/app
COPY --from=builder /opt/app/.venv .venv
COPY app.py ./
ENV PATH="/opt/app/.venv/bin:$PATH" PYJO_MODE=production
RUN useradd --system --uid 999 app
USER 999
ARG PORT=3000
ENV PORT=${PORT}
ENV PYJO_GRACEFUL_TIMEOUT=8 PYJO_WORKERS=1
EXPOSE ${PORT}
HEALTHCHECK --timeout=3s --start-period=30s --start-interval=1s CMD ["python", "-c", "import http.client, os, sys; c = http.client.HTTPConnection('127.0.0.1', int(os.environ['PORT']), timeout=2); c.request('GET', '/health/live'); sys.exit(c.getresponse().status != 200)"]
CMD ["python", "app.py", "prefork"]

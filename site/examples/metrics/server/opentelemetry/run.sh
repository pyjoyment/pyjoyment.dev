# The collector, which passes the metrics on to any backend
docker run --rm -p 4318:4318 -v "$PWD/collector.yaml:/etc/otelcol/config.yaml:ro" otel/opentelemetry-collector

# The name of the service, the collector, and an export every 5 seconds instead of a minute
export OTEL_SERVICE_NAME=shop
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
export OTEL_METRIC_EXPORT_INTERVAL=5000
uv run app.py prefork

# An order, which the log of the collector shows a moment later as shop.orders
curl -X POST http://127.0.0.1:3000/orders --json '{"amount": 42}'

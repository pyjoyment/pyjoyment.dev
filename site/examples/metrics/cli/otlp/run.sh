# The collector of the scenario "OpenTelemetry collector" of the server, or a backend that takes OTLP
export OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318
export OTEL_SERVICE_NAME=report

# The same instance in each run, as a random one would start new series each time
export OTEL_RESOURCE_ATTRIBUTES=service.instance.id=cron

uv run report.py orders.csv

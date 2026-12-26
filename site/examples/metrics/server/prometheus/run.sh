# The server with its workers, whose metrics a scrape of any of them has together
uv run app.py prefork

# An order, and the metrics as Prometheus reads them
curl -X POST http://127.0.0.1:3000/orders --json '{"amount": 42}'
curl http://127.0.0.1:3000/metrics

# Prometheus on http://127.0.0.1:9090
docker run --rm -p 9090:9090 --add-host=host.docker.internal:host-gateway \
  -v "$PWD/prometheus.yml:/etc/prometheus/prometheus.yml:ro" prom/prometheus

# Its queries: the orders by their status, and the duration of 95% of the requests by their routes
#
#   sum by (status) (rate(shop_orders_total[5m]))
#   histogram_quantile(0.95, sum by (le, http_route) (rate(http_server_request_duration_seconds_bucket[5m])))

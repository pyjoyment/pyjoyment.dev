# The scenario once, by hand, against the live shop
export SHOP_URL=https://shop.example.com
uv run --with Pyjoyment scenario.py

# The service that runs it every minute, and its results for Prometheus
uv run monitoring.py daemon -l http://127.0.0.1:9101
curl -s http://127.0.0.1:9101/metrics | grep pyjo_prove

# The same without a service, from cron, in a file for the textfile collector of node_exporter
uv run --with Pyjo-Prometheus pyjo-prove \
  --formatter Pyjo.Prometheus.Formatter=/var/lib/node_exporter/shop.prom scenario.py

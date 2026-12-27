uv run app.py prefork

# A project of PyPI, one that does not exist, and the durations of the requests to PyPI
curl http://127.0.0.1:3000/releases/Pyjoyment
curl http://127.0.0.1:3000/releases/no-such-project-of-pypi
curl -s http://127.0.0.1:3000/metrics | grep http_client_request_duration_seconds_count

# The queries of Prometheus: the duration of 95% of the requests to each service, and the part of them that failed
#
#   histogram_quantile(0.95, sum by (le, server_address) (rate(http_client_request_duration_seconds_bucket[5m])))
#   sum by (server_address) (rate(http_client_request_duration_seconds_count{error_type!=""}[5m]))
#     / sum by (server_address) (rate(http_client_request_duration_seconds_count[5m]))

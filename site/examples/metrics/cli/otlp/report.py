# /// script
# dependencies = ["Pyjo-OpenTelemetry", "Pyjoyment"]
# ///

import Pyjo.Metrics
import Pyjo.OpenTelemetry.MetricReader

import csv
import sys
import time


if len(sys.argv) != 2:
    sys.exit('Usage: report.py ORDERS.csv')

# The collector or the backend of OTEL_EXPORTER_OTLP_ENDPOINT
reader = Pyjo.OpenTelemetry.MetricReader.new()
metrics = Pyjo.Metrics.singleton.add_reader(reader)

# A run of a job is short, so its values are gauges of the last run, not counters, which start from zero each time
meter = metrics.meter('report')
orders = meter.create_gauge('report.orders', unit='{order}', description='Orders of the last report.')
duration = meter.create_gauge('report.duration', unit='s', description='Duration of the last report.')
success = meter.create_gauge('report.success', description='Whether the last report was made.')

start = time.monotonic()
success.set(0)
try:
    counts = {'paid': 0, 'declined': 0}
    with open(sys.argv[1], newline='') as file:
        for row in csv.DictReader(file):
            counts[row['status']] += 1
    for status, count in counts.items():
        orders.set(count, {'status': status})
        print(f'{status}: {count}')
    success.set(1)

# No event loop runs the export of every minute here, so the script sends its metrics itself, also when it fails. A
# collector that is down is a warning in the log, not an error of the job
finally:
    duration.set(time.monotonic() - start)
    reader.flush(timeout=5)

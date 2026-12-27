# /// script
# dependencies = ["Pyjoyment"]
# ///

import Pyjo.Metrics
import Pyjo.Metrics.Export
import Pyjo.Promise
import Pyjo.UserAgent

import sys


urls = sys.argv[1:] or ['https://pyjoyment.dev', 'https://pypi.org/pypi/Pyjoyment/json', 'https://github.com/pyjoyment']

# The user agent measures its requests once a reader is there, and costs nothing without one
metrics = Pyjo.Metrics.new()
reader = Pyjo.Metrics.Export.MetricReader.new()
metrics.add_reader(reader)
ua = Pyjo.UserAgent.new(metrics=metrics, connect_timeout=5, request_timeout=20)

# Five requests of each URL, four at a time; one without a response is measured too
Pyjo.Promise.map(
    lambda url: ua.get_p(url).catch(lambda e: print(f'{url}: {e}', file=sys.stderr)), *urls * 5, concurrency=4
).wait()

# The histogram http.client.request.duration of OpenTelemetry, with a point for each server and status
print(f'{"server":<24}{"status":<8}{"count":>5}{"min":>9}{"mean":>9}{"max":>9}')
for resource in reader.collect().resource_metrics:
    for scope in resource.scope_metrics:
        for metric in scope.metrics:
            if metric.name == 'http.client.request.duration':
                for point in metric.data.data_points:
                    server = point.attributes['server.address']
                    status = point.attributes.get('http.response.status_code', 'error')
                    mean = point.sum / point.count
                    print(f'{server:<24}{status:<8}{point.count:>5}{point.min:>8.3f}s{mean:>8.3f}s{point.max:>8.3f}s')

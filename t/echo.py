import Pyjo.Metrics.Export
import Pyjo.Test.Pyjo

from Pyjo.File import curfile
from Pyjo.Test import *


# The echo of Cloud Run, as a server of its own
ECHO = curfile().dirname().sibling('echo', 'app.py')

t = Pyjo.Test.Pyjo.new(ECHO)

# The metrics record from the moment that they have a reader, as the plugin OpenTelemetry on Cloud Run
reader = Pyjo.Metrics.Export.MetricReader.new()
t.app.metrics.add_reader(reader)


def values() -> dict:
    return {
        (metric.name, point.attributes.get('type')): point.value
        for resource in reader.collect().resource_metrics
        for scope in resource.scope_metrics
        if scope.scope.name == 'echo'
        for metric in scope.metrics
        for point in metric.data.data_points
    }


with subtest('Page'):
    t.get_ok('/echo').status_is(200).content_type_like(r'^text/plain').header_is('Cache-Control', 'no-cache')
    t.content_like(r'wss://pyjoyment\.dev/echo')
    t.get_ok('/').status_is(404)

with subtest('Probes'):
    t.get_ok('/health/live').status_is(200)
    t.get_ok('/health/ready').status_is(200)

with subtest('Text and binary'):
    t.websocket_ok('/echo').send_ok('I ♥ Pyjoyment!').message_ok().message_is('I ♥ Pyjoyment!')
    t.send_ok({'binary': b'\x00\xff'}).message_ok().message_is({'binary': b'\x00\xff'})
    t.send_ok({'json': {'n': 1}}).message_ok().json_message_is('/n', 1).finish_ok()

with subtest('Too big a message'):
    t.websocket_ok('/echo').send_ok('a' * 4097).finished_ok(1009)

with subtest('Too many messages'):
    t.websocket_ok('/echo')
    # Two seconds of the rate at once, as the first ones can be of the second before
    for _ in range(40):
        t.tx.send('a' * 4000)
    t.finished_ok(1013)

with subtest('Metrics'):
    metrics = values()
    is_ok(metrics['echo.connections', None], 0, 'no open connections')
    ok(metrics['echo.messages', 'text'] >= 2, 'messages of text')
    is_ok(metrics['echo.messages', 'binary'], 1, 'one message of binary')
    ok(metrics['echo.rejected', None] >= 1, 'a connection over the rate')

done_testing()

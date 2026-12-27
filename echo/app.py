"""
app.py - The echo of WebSockets of pyjoyment.dev
================================================
::

    uv run --directory echo python app.py daemon

The service of Cloud Run behind ``wss://pyjoyment.dev/echo``, which CloudFront
passes on to it, as a function of AWS Lambda has no WebSockets.
"""

import Pyjo.GCP.Client
import Pyjo.GCP.Resource
import Pyjo.Metrics
import Pyjo.Metrics.Runtime
import Pyjo.UserAgent

from Pyjo.Util import steady_time
from Pyjoyment.Lite import *

import os


# The bytes that a client sends in a message
MAX_MESSAGE = 4096

# The bytes a second that all the clients send to an instance, as anybody can connect, and each byte comes back over
# the traffic that Google Cloud and CloudFront bill
MAX_RATE = 65536

plugin('Health', livez='/health/live', readyz='/health/ready', healthz=None)

# The metrics, sent to the Telemetry API of OTEL_EXPORTER_OTLP_ENDPOINT, which takes 200 data points in a request, and
# which files them under the region and the service. The requests of the tokens have metrics of their own, which nobody
# reads
if os.environ.get('OTEL_EXPORTER_OTLP_ENDPOINT'):
    gcp = Pyjo.GCP.Client.new(service='telemetry', ua=Pyjo.UserAgent.new(metrics=Pyjo.Metrics.new()))
    plugin('OpenTelemetry', authorize=gcp.authorize, max_data_points=200)

    @hook('after_server_start')
    async def after_server_start(server, app):
        attributes = await Pyjo.GCP.Resource.new().detect_p()
        app.metrics.resource = {**attributes, **app.metrics.resource}


Pyjo.Metrics.Runtime.new(app.metrics)
meter = app.metrics.meter('echo')
connections = meter.create_up_down_counter('echo.connections', unit='{connection}', description='Open WebSockets.')
messages = meter.create_counter('echo.messages', unit='{message}', description='Messages sent back.')
rejected = meter.create_counter('echo.rejected', unit='{connection}', description='WebSockets closed over the rate.')

window = {'second': 0, 'bytes': 0}


def within_rate(size: int) -> bool:
    if (second := int(steady_time())) != window['second']:
        window.update(second=second, bytes=0)
    window['bytes'] += size
    return window['bytes'] <= MAX_RATE


# Each message comes back as it is, text as text and binary as binary
@websocket('/echo')
def echo(c):
    c.inactivity_timeout(60)
    c.tx.max_websocket_size = MAX_MESSAGE
    connections.add(1)

    @c.on('finish')
    def finish(c, code, reason):
        connections.add(-1)

    # Each frame counts, also a ping, which the server answers itself, with the most bytes of its header
    @c.on('frame')
    def frame(c, frame):
        if not within_rate(len(frame[5]) + 14):
            rejected.add(1)
            c.finish(1013, 'Try again later')

    @c.on('message')
    def message(c, msg):
        if window['bytes'] <= MAX_RATE:
            messages.add(1, {'type': 'text' if isinstance(msg, str) else 'binary'})
            c.send(msg if isinstance(msg, str) else {'binary': msg})


# A browser that opens the URL as a page, after the WebSocket, as a route of GET takes its handshake too
@get('/echo')
def usage(c):
    c.res.headers.cache_control = 'no-cache'
    c.render(text='An echo of WebSockets: connect to wss://pyjoyment.dev/echo\n', format='txt')


app.start()

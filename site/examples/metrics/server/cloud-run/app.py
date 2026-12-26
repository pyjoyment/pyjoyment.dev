# /// script
# dependencies = ["Pyjo-GCP", "Pyjo-OpenTelemetry"]
# ///

import Pyjo.GCP.Client
import Pyjo.GCP.Resource
import Pyjo.Metrics
import Pyjo.UserAgent

from Pyjoyment.Lite import *

import os


# The probes of service.yaml. Cloud Run keeps some paths that end with "z" for itself, as "/healthz"
plugin('Health', livez='/health/live', readyz='/health/ready', healthz=None)

# The metrics of Pyjoyment and of the application, sent to Cloud Monitoring with OTLP and the token of the service account,
# without a collector next to the application. The requests of the tokens have metrics of their own, which nobody
# reads, and the Telemetry API takes 200 data points in a request
if os.environ.get('OTEL_EXPORTER_OTLP_ENDPOINT'):
    gcp = Pyjo.GCP.Client.new(service='telemetry', ua=Pyjo.UserAgent.new(metrics=Pyjo.Metrics.new()))
    plugin('OpenTelemetry', authorize=gcp.authorize, max_data_points=200)

    # The project, the region and the instance, which Cloud Monitoring files the metrics under
    @hook('after_server_start')
    async def after_server_start(server, app):
        attributes = await Pyjo.GCP.Resource.new().detect_p()
        app.metrics.resource = {**attributes, **app.metrics.resource}


# The metric of the application, which Cloud Run cannot know
orders = app.metrics.meter('shop').create_counter('shop.orders', unit='{order}', description='Orders.')


@post('/orders')
def order(c):
    paid = (c.req.json('/amount') or 0) > 0
    orders.add(1, {'status': 'paid' if paid else 'declined'})
    c.render(json={'paid': paid}, status=201)


app.start()

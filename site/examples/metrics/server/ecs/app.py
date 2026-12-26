# /// script
# requires-python = ">=3.15"
# dependencies = ["Pyjo-AWS", "Pyjo-OpenTelemetry"]
# ///

import Pyjo.AWS.Client
import Pyjo.AWS.Resource
import Pyjo.Metrics
import Pyjo.UserAgent

from Pyjoyment.Lite import *

import os


# /livez of the health check of the container of the task definition
plugin('Health')

# The metrics of Pyjoyment and of the application, sent to CloudWatch with OTLP, signed with the role of the task, without
# an agent or a collector next to the application. The requests of the credentials have metrics of their own, which
# nobody reads, and CloudWatch takes 1000 data points in a request
if os.environ.get('OTEL_EXPORTER_OTLP_ENDPOINT'):
    aws = Pyjo.AWS.Client.new(service='monitoring', ua=Pyjo.UserAgent.new(metrics=Pyjo.Metrics.new()))
    plugin('OpenTelemetry', authorize=aws.authorize, max_data_points=1000)

    # The task, the cluster and the region, which are labels of the metrics
    @hook('after_server_start')
    async def after_server_start(server, app):
        attributes = await Pyjo.AWS.Resource.new().detect_p()
        app.metrics.resource = {**attributes, **app.metrics.resource}


# The metric of the application, which ECS cannot know
orders = app.metrics.meter('shop').create_counter('shop.orders', unit='{order}', description='Orders.')


@post('/orders')
def order(c):
    paid = (c.req.json('/amount') or 0) > 0
    orders.add(1, {'status': 'paid' if paid else 'declined'})
    c.render(json={'paid': paid}, status=201)


app.start()

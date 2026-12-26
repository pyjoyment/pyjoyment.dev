# /// script
# dependencies = ["Pyjo-Prometheus", "Pyjoyment"]
# ///

import Pyjo.Metrics
import Pyjo.Metrics.Runtime
import Pyjo.Promise

from Pyjoyment.Lite import *


# The metrics on /metrics, of all the workers of the server: those of Pyjoyment, as the duration of the requests by their
# routes, and those below
plugin('Prometheus')

# The CPU time, the memory and the garbage collector of each worker
Pyjo.Metrics.Runtime.new(app.metrics)

# The metrics of the application: a counter, a histogram and a gauge, which a scrape reads
meter = app.metrics.meter('shop')
orders = meter.create_counter('shop.orders', unit='{order}', description='Orders.')
payment = meter.create_histogram(
    'shop.payment.duration',
    unit='s',
    description='Duration of the payment of an order.',
    explicit_bucket_boundaries_advisory=[0.1, 0.5, 1, 5],
)
queue = []
meter.create_observable_gauge(
    'shop.queue.size',
    callbacks=[lambda options: [Pyjo.Metrics.Observation(len(queue))]],
    unit='{order}',
    description='Orders to send.',
)


# The payment gateway, which takes its time
async def pay(order):
    await Pyjo.Promise.timer(0.2)
    return order.get('amount', 0) > 0


# An attribute has few values, as the status, never the number of an order, as each value is a series of its own
@post('/orders')
async def order(c):
    data = c.req.json() or {}
    with payment.time():
        paid = await pay(data)
    orders.add(1, {'status': 'paid' if paid else 'declined'})
    if paid:
        queue.append(data)
    c.render(json={'paid': paid}, status=201)


app.start()

# /// script
# dependencies = ["Pyjo-OpenTelemetry", "Pyjoyment"]
# ///

import Pyjo.Metrics.Runtime

from Pyjoyment.Lite import *


# The metrics of Pyjoyment and of the application, which each worker sends to the collector every minute, and once more
# when it stops. The variables of OpenTelemetry configure it, without its SDK
plugin('OpenTelemetry')

# The CPU time, the memory and the garbage collector of each worker
Pyjo.Metrics.Runtime.new(app.metrics)

# The metric of the application
orders = app.metrics.meter('shop').create_counter('shop.orders', unit='{order}', description='Orders.')


@post('/orders')
def order(c):
    paid = (c.req.json('/amount') or 0) > 0
    orders.add(1, {'status': 'paid' if paid else 'declined'})
    c.render(json={'paid': paid}, status=201)


app.start()

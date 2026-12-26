# /// script
# dependencies = ["Pyjo-Prometheus", "Pyjoyment"]
# ///

from Pyjoyment.Lite import *


plugin('Prometheus')

orders = app.metrics.meter('shop').create_counter('shop.orders', unit='{order}', description='Orders.')


@post('/orders')
def order(c):
    paid = (c.req.json('/amount') or 0) > 0
    orders.add(1, {'status': 'paid' if paid else 'declined'})
    c.render(json={'paid': paid}, status=201)


app.start()

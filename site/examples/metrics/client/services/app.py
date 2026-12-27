# /// script
# dependencies = ["Pyjo-Prometheus", "Pyjoyment"]
# ///

import Pyjo.Exception

from Pyjoyment.Lite import *


# The requests that the application makes are on /metrics next to the ones that it serves
plugin('Prometheus')

app.ua.connect_timeout = 2
app.ua.request_timeout = 5


# The service that is slow or fails is in the label server_address, and its status in http_response_status_code; the
# label error_type is _OTHER for a request without a response, as after a timeout
@get('/releases/:name')
async def releases(c):
    try:
        tx = await c.ua().get_p(f'https://pypi.org/pypi/{c.param("name")}/json')
    except Pyjo.Exception.object as e:
        return c.render(json={'error': e.message}, status=504)
    if not tx.res.is_success:
        return c.render(json={'error': f'PyPI: {tx.res.code}'}, status=404 if tx.res.code == 404 else 502)
    c.render(json={'version': tx.res.json('/info/version')})


app.start()

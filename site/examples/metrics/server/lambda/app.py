# /// script
# requires-python = ">=3.15"
# dependencies = ["Pyjo-AWS"]
# ///

from Pyjoyment.Lite import *


# The metrics of Pyjoyment and of the application, which each invocation writes to the log of the function, and of which
# CloudWatch makes metrics: no request, no permission besides the one of the log, and nothing outside of Lambda. Each
# combination of the dimensions is billed as a metric
plugin('CloudWatch', namespace='Shop', dimensions=['http.route', 'http.response.status_code', 'status'])

# The metric of the application, which Lambda cannot know
orders = app.metrics.meter('shop').create_counter('shop.orders', unit='{order}', description='Orders.')


@post('/orders')
def order(c):
    paid = (c.req.json('/amount') or 0) > 0
    orders.add(1, {'status': 'paid' if paid else 'declined'})
    c.render(json={'paid': paid}, status=201)


# The handler "app.handler" of the event function, and the command of the arguments otherwise
handler = app.start()

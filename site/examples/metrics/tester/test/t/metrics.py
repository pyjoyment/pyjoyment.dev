import Pyjo.Test.Pyjo

from Pyjo.File import curfile
from Pyjo.Test import *


t = Pyjo.Test.Pyjo.new(curfile().dirname().sibling('app.py'))

with subtest('Orders by their status'):
    for amount in 42, 17, 0:
        t.post_ok('/orders', json={'amount': amount}).status_is(201)
    (
        t.get_ok('/metrics')
        .status_is(200)
        .content_like(r'(?m)^shop_orders_total\{.*status="paid"\} 2$')
        .content_like(r'(?m)^shop_orders_total\{.*status="declined"\} 1$')
    )

# The label has the pattern of the route, as a path of its own for each request would be a series of its own
with subtest('Requests by their routes'):
    t.get_ok('/orders/1001').status_is(404)
    (
        t.get_ok('/metrics')
        .content_like(r'(?m)^http_server_request_duration_seconds_count\{.*http_route="/orders".*\} 3$')
        .content_unlike(r'/orders/1001')
    )

done_testing()

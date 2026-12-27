import Pyjo.Test.Pyjo

from Pyjo.File import curfile
from Pyjo.Test import *


# The echo of Cloud Run, as a server of its own
ECHO = curfile().dirname().sibling('echo', 'app.py')

t = Pyjo.Test.Pyjo.new(ECHO)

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

done_testing()

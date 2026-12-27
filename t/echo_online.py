import Pyjo.Test.Pyjo

from Pyjo.Test import *

import os


# A server that runs already, as the container of the image of the echo, or the service behind CloudFront
if not (url := os.environ.get('ECHO_URL')):
    plan(skip_all='set ECHO_URL to enable this test, as wss://pyjoyment.dev/echo')

t = Pyjo.Test.Pyjo.new()


# The first connection can wait for the start of an instance
@subtest('Echo', reruns=5, reruns_delay=2)
def echo():
    t.websocket_ok(url).send_ok('I ♥ Pyjoyment!').message_ok().message_is('I ♥ Pyjoyment!').finish_ok()


@subtest('Page')
def page():
    t.get_ok(url.replace('ws', 'http', 1)).status_is(200).content_like(r'wss://pyjoyment\.dev/echo')


done_testing()

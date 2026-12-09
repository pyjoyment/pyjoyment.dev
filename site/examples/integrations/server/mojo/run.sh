uv add Pyjoyment mojolicious

# The reactor of asyncio, the default one, as PYJO_REACTOR=Pyjo.Reactor.Poll cannot run an application of ASGI
uv run app.py prefork -w 4 -l 'http://*:8000'

curl http://127.0.0.1:8000/mojo/hello/Pyjo                               # Hello Pyjo!
curl -H 'Accept: application/json' http://127.0.0.1:8000/mojo/hello/Pyjo # {"hello":"Pyjo"}
curl -N http://127.0.0.1:8000/mojo/events                                # data: Event 0 ...
open http://127.0.0.1:8000/mojo/                                         # WebSocket and Server-Sent Events in the page

from Pyjoyment.Lite import *


@get('/')
def index(c):
    c.render(text='Hello from Pyjoyment')


# hello.py of mojo.py under /mojo, as a task of asyncio in the event loop of the server, whose url_for makes the URLs
# under /mojo with root_path of ASGI, and whose app.start() does nothing on import
plugin('Mount', {'/mojo': 'hello:app'})

app.start()

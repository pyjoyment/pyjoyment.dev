# /// script
# dependencies = ["Pyjoyment", "Pyjoyment-Plugin-JinjaRenderer"]
# ///

from Pyjoyment.Lite import *


app.secrets = ['Change this secret']

# The files with the extension jinja, and those of the actions that do not name their handler; ep still renders its own,
# so an application can use both
plugin('JinjaRenderer', template={'trim_blocks': True, 'lstrip_blocks': True})
app.renderer.default_handler = 'jinja'

items = ['Bread', 'Milk']


# templates/index.html.jinja, with the values of the stash as its variables
@get('/')
def index(c):
    c.render('index', items=items)


# The form of the template posts here, by the name of the route
@post('/', 'add')
def add(c):
    v = c.validation()
    if v.csrf_protect().has_error('csrf_token'):
        return c.render(text='Bad CSRF token', status=403)
    v.required('item', 'trim', 'not_empty').size(1, 30)
    if v.has_error():
        return c.render('index', items=items, status=400)
    items.append(v.param('item'))
    c.flash(added=v.param('item'))
    c.redirect_to('/')


app.start()

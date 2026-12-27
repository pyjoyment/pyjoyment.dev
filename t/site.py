import Pyjo.App.Lambda
import Pyjo.Test.Pyjo

from Pyjo.File import curfile
from Pyjo.Test import *

import os
import re


# The application of site/, as a server of its own, and as the event function of the Function URL behind CloudFront,
# with its events, as Lambda runs it
SITE = curfile().dirname().sibling('site')


def secure(t: Pyjo.Test.Pyjo.object) -> None:
    t.header_like(
        'Content-Security-Policy',
        r"^default-src 'self'(?: 'nonce-[^']+')?; script-src 'self' https://\*\.googletagmanager\.com(?: 'nonce-[^']+')?;",
    )
    t.header_like('Content-Security-Policy', r"; frame-ancestors 'none'$")
    t.header_like('Permissions-Policy', r'^clipboard-write=\(self\), accelerometer=\(\),.* camera=\(\),')
    t.header_is('X-Content-Type-Options', 'nosniff').header_is('Referrer-Policy', 'strict-origin-when-cross-origin')
    t.header_is('Cross-Origin-Opener-Policy', 'same-origin')


def check(t: Pyjo.Test.Pyjo.object, cache: str, analytics: bool) -> None:
    with subtest('Page'):
        t.get_ok('/').status_is(200).content_type_like(r'^text/html').header_is('Cache-Control', cache)
        gtm = 'head script[src="https://www.googletagmanager.com/gtm.js?id=GTM-5NGTPTM6"]'
        if analytics:
            t.element_exists(gtm).element_exists(gtm.replace('head ', 'head script[src="/js/gtm.js"]:not([async]) + '))
        else:
            t.element_exists_not(gtm).element_exists_not('script[src="/js/gtm.js"]')

        # No inline script nor style, which the Content-Security-Policy does not take
        t.element_exists_not('script:not([src])').element_exists_not('style, [style]')
        secure(t)
        t.element_exists('h1 img[alt="Pyjoyment"]')

        # The joystick of the logo, which sends an echo, hidden without JavaScript
        t.element_exists('.logo > button.joystick[hidden][aria-label][data-src="/img/joystick.svg"]')
        t.header_like('Content-Security-Policy', r"; connect-src 'self' wss://pyjoyment\.dev ")
        t.text_is('.tagline', 'Glue, run and ship Python applications. Zero dependencies.')
        t.text_is('.feature[href="/http"]', 'HTTP').text_is('.role[href="/server"]', 'Server')
        t.element_exists_not('[aria-current]').element_exists_not('.scenarios')

        # The footer, outside of <main>, which the script swaps
        t.text_like('body > footer .copyright', r'^© 2014–\d{4} Piotr Roszatycki$')
        t.element_count_is('footer .badges img[src^="https://img.shields.io/"][alt]', 5)
        t.element_exists('footer a[href="https://github.com/pyjoyment/pyjoyment.dev"][target="_blank"]')

    with subtest('Feature'):
        t.get_ok('/http').status_is(200).text_is('title', 'HTTP | Pyjoyment')
        t.text_is('.feature[aria-current]', 'HTTP').attr_is('.feature[aria-current]', 'href', '/')
        t.attr_is('[data-id="role-server"]', 'href', '/http/server')

    with subtest('Role'):
        t.get_ok('/server').status_is(200).text_is('.role[aria-current]', 'Server')
        t.attr_is('.role[aria-current]', 'href', '/').attr_is('[data-id="role-tester"]', 'href', '/tester')

        # Another role replaces the one selected
        t.get_ok('/application/tester').status_is(200).text_is('title', 'Application Tester | Pyjoyment')
        t.attr_is('link[rel="canonical"]', 'href', 'https://pyjoyment.dev/application/tester')
        t.attr_is('[data-id="role-server"]', 'href', '/application/server')
        t.attr_is('[data-id="role-tester"]', 'href', '/application')
        t.attr_is('[data-id="feature-http"]', 'href', '/http/tester')
        t.text_is('.scenario[href="/application/tester/test"]', 'Test of an application')

        t.get_ok('/application/server+tester').status_is(404)

    with subtest('Scenario'):
        t.get_ok('/http/server/lambda').status_is(200).text_is('.scenario[aria-current]', 'AWS Lambda function')
        t.text_is('title', 'HTTP Server: AWS Lambda function | Pyjoyment')
        t.text_is('#tab-0', 'app.py').text_is('#tab-1', 'build.sh')
        t.text_like('#panel-0 code.language-python', r'handler = app\.start\(\)')
        t.element_exists('#panel-1 code.language-bash')
        t.element_exists_not('script:not([src])').element_exists_not('style, [style]')

        # The actions of a file: the clipboard, and its source on GitHub
        t.text_is('#panel-0 .copy', 'Copy')
        source = 'https://github.com/pyjoyment/pyjoyment.dev/blob/main/site/examples/http/server/lambda/app.py'
        t.attr_is('#panel-0 a.source', 'href', source).attr_is('#panel-0 a.source', 'target', '_blank')

        # The templates of Jinja, as they are
        t.get_ok('/html/server/jinja').status_is(200).text_is('#tab-1', 'templates/index.html.jinja')
        t.text_like('#panel-1 code.language-xml', r'^{% extends "layouts/base\.html\.jinja" %}')

        # HCL of OpenTofu next to the AWS CLI, with the highlighting of public/js/hcl.js
        t.get_ok('/aws/server/lambda').status_is(200).text_is('#tab-2', 'main.tf')
        t.element_exists('#panel-2 code.language-hcl').element_exists('script[src="/js/hcl.js"]')

        t.get_ok('/metrics/server').status_is(200).text_is('title', 'Metrics Server | Pyjoyment')
        t.element_count_is('.scenario:not(.soon)', 5)
        t.get_ok('/metrics/server/prometheus').status_is(200).text_is('#tab-1', 'prometheus.yml')
        t.element_exists('#panel-1 code.language-yaml')
        t.get_ok('/metrics').status_is(200).element_exists_not('.chip.role.empty')
        for role in 'client', 'cli', 'tester':
            t.get_ok(f'/metrics/{role}').status_is(200).element_count_is('.scenario:not(.soon)', 2)

        # The order and the titles of the tabs of the catalog
        t.get_ok('/mcp/cli/claude').status_is(200).text_is('#tab-0', 'claude.sh').text_is('#tab-1', '.mcp.json')

        # The page of not found of Pyjoyment, whose inline script and style have the nonce, which no cache keeps
        t.get_ok('/http/server/missing').status_is(404).header_is('Cache-Control', 'private')
        t.get_ok('/missing/server').status_is(404)

    with subtest('Dynamic'):
        t.get_ok('/hello').status_is(200).json_is('/hello', 'World').header_is('Cache-Control', None)
        t.get_ok('/hello/Sara').status_is(200).json_is('/hello', 'Sara')
        secure(t)

    with subtest('Static'):
        t.get_ok('/css/site.css').status_is(200).content_type_like(r'^text/css')
        t.header_is('Cache-Control', cache)

        # A revalidation keeps the Cache-Control of the file
        etag = t.tx.res.headers.etag
        t.get_ok('/css/site.css', {'If-None-Match': etag}).status_is(304).header_is('Cache-Control', cache)
        secure(t)

        # The files of Pyjoyment, as the logo, too
        t.get_ok('/pyjo/logo-black-4x.svg').status_is(200).header_is('Cache-Control', cache)
        secure(t)

        # The joystick of the logo, with the groups of its stick that public/css/site.css leans
        t.get_ok('/img/joystick.svg').status_is(200).content_like(r'viewBox="0 0 86 76"')
        t.element_count_is('g.stick', 2)

        # The snippet of Google Tag Manager, in a file of its own for the Content-Security-Policy
        t.get_ok('/js/gtm.js').status_is(200).content_like(r'gtag\("js", new Date\(\)\);')

    with subtest('Not found'):
        t.get_ok('/missing').status_is(404)
        secure(t)
        nonce = t.tx.res.dom().at('style[nonce]').attr('nonce')
        t.header_like('Content-Security-Policy', rf"^default-src 'self' 'nonce-{re.escape(nonce)}';")


with subtest('Server'):
    # Nothing is kept in development
    t = Pyjo.Test.Pyjo.new(SITE.child('app.py'))
    check(t, 'no-cache', analytics=False)

    # No HSTS over HTTP
    t.get_ok('/').status_is(200).header_exists_not('Strict-Transport-Security')

if os.name == 'nt':
    skip('Lambda functions need pipes that the event loop watches, which Windows does not have')
else:
    with subtest('Function'):
        env = {'PYJO_MODE': 'production'}
        with Pyjo.App.Lambda.new(function='app.handler', task_root=SITE.to_str(), payload='2.0', env=env) as function:
            t = Pyjo.Test.Pyjo.new(function)
            check(t, 'public, max-age=3600, s-maxage=604800', analytics=True)

            # HTTPS of the Function URL, which CloudFront takes
            t.get_ok('/').status_is(200).header_is('Strict-Transport-Security', 'max-age=31536000')

done_testing()

"""
deploy_echo.py - Deployment of the echo of pyjoyment.dev
========================================================
::

    python deploy_echo.py europe-west1-docker.pkg.dev/pyjoyment/pyjoyment-dev/echo@sha256:...

Updates the image of the service of Cloud Run, whose skeleton is of
``tofu/``, and waits until its new revision serves the requests, with
:mod:`Pyjo.GCP.Client`, with the Application Default Credentials, as those of
the OIDC of GitHub Actions, or of ``gcloud auth application-default login``.
"""

import Pyjo.Exception
import Pyjo.GCP.Call
import Pyjo.GCP.Client
import Pyjo.Log

from Pyjo.Util import getopt

import sys
import time

from typing import Any


SERVICE = 'projects/pyjoyment/locations/europe-west1/services/pyjoyment-dev-echo'


# The service itself tells the end of an update, as the role of the deployment, of this service only, does not take
# the operations of the project
def updated(run: Pyjo.GCP.Client.object, service: str, generation: int, interval: float = 2) -> dict[str, Any]:
    for _ in range(90):
        state = run.call(Pyjo.GCP.Call.new('GET', f'/v2/{service}'))
        # int64 is a string in the JSON of Google
        if int(state.get('observedGeneration', 0)) >= generation and not state.get('reconciling'):
            condition = state.get('terminalCondition', {})
            if condition.get('state') == 'CONDITION_SUCCEEDED':
                return state
            raise Pyjo.Exception.new(f'The update of {service} failed: {condition.get("message")}')
        time.sleep(interval)
    raise Pyjo.Exception.new(f'The update of {service} is not done after three minutes')


def main(args: list[str]) -> None:
    if not (opts := getopt(args, {'s|service=s': None})) or len(args) != 1:
        sys.exit(__doc__)
    service, image = opts.service or SERVICE, args[0]
    log = Pyjo.Log.new()
    run = Pyjo.GCP.Client.new(service='run')

    state = run.call(Pyjo.GCP.Call.new('GET', f'/v2/{service}'))
    generation, template = int(state['generation']), state['template']

    # The same image makes no new generation
    if template['containers'][0]['image'] != image:
        # The whole template, as a mask of the update does not take the list containers apart, but the name of the
        # revision, if it has any, which a new one cannot have again
        template.pop('revision', None)
        template['containers'][0]['image'] = image
        body = {'template': template, 'etag': state['etag']}
        run.call(Pyjo.GCP.Call.new('PATCH', f'/v2/{service}', body, query={'updateMask': 'template'}))
        generation += 1

    state = updated(run, service, generation)
    log.info(f'[revision] {state["latestReadyRevision"].rpartition("/")[2]} {image}')


if __name__ == '__main__':
    main(sys.argv[1:])

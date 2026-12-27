"""
deploy_echo.py - Deployment of the echo of pyjoyment.dev
========================================================
::

    python deploy_echo.py echo/dist/source.tar.gz

Uploads ``source.tar.gz`` of ``generate cloud-run-source`` to the bucket of
the echo, gives it to the service of Cloud Run, whose skeleton is of
``tofu/``, with the base image and the command that run it, and waits until
its new revision serves the requests, with :mod:`Pyjo.GCP.Client`, with the
Application Default Credentials, as those of the OIDC of GitHub Actions, or
of ``gcloud auth application-default login``.
"""

import Pyjo.Exception
import Pyjo.File
import Pyjo.GCP.Call
import Pyjo.GCP.Client
import Pyjo.GCP.Error
import Pyjo.Log

from Pyjo.Util import getopt

import hashlib
import sys
import time

from typing import Any


BUCKET = 'pyjoyment-pyjoyment-dev-echo'
SERVICE = 'projects/pyjoyment/locations/europe-west1/services/pyjoyment-dev-echo'

# The base image of the Python of "generate cloud-run-source --python 3.15", and the command that the generator tells
BASE_IMAGE = 'europe-west1-docker.pkg.dev/serverless-runtimes/google-24/runtimes/python315'
COMMAND = ['python', 'app.py', 'prefork']


# The media upload of the JSON API, whose body is the archive, not JSON
class Upload(Pyjo.GCP.Call.object):
    def __init__(self, bucket: str, name: str, content: bytes) -> None:
        path = f'/upload/storage/v1/b/{bucket}/o'
        super().__init__('POST', path, query={'uploadType': 'media', 'name': name, 'ifGenerationMatch': 0})
        self.content = content

    def build_tx(self, ua: Any, url: Any) -> Any:
        url = Pyjo.GCP.Call.url_for(url, self.path, self.query)
        return ua.build_tx(self.method, url, {'Content-Type': 'application/gzip'}, self.content)


# The name of the archive has its hash, so an object that exists is the same archive, of a deployment before
def upload(storage: Pyjo.GCP.Client.object, bucket: str, content: bytes) -> dict[str, Any]:
    name = f'source-{hashlib.sha256(content).hexdigest()[:12]}.tar.gz'
    try:
        return storage.call(Upload(bucket, name, content))
    except Pyjo.GCP.Error.object as e:
        if e.code != 412:
            raise
    return storage.call(Pyjo.GCP.Call.new('GET', f'/storage/v1/b/{bucket}/o/{name}'))


# The service itself tells the end of an update, as the role of the deployment, of this service only, does not take
# the operations of the project
def updated(run: Pyjo.GCP.Client.object, service: str, generation: int) -> dict[str, Any]:
    for _ in range(90):
        state = run.call(Pyjo.GCP.Call.new('GET', f'/v2/{service}'))
        # int64 is a string in the JSON of Google
        if int(state.get('observedGeneration', 0)) >= generation and not state.get('reconciling'):
            condition = state.get('terminalCondition', {})
            if condition.get('state') == 'CONDITION_SUCCEEDED':
                return state
            raise Pyjo.Exception.new(f'The update of {service} failed: {condition.get("message")}')
        time.sleep(2)
    raise Pyjo.Exception.new(f'The update of {service} is not done after three minutes')


def main(args: list[str]) -> None:
    if not (opts := getopt(args, {'b|bucket=s': None, 's|service=s': None})) or len(args) != 1:
        sys.exit(__doc__)
    bucket, service = opts.bucket or BUCKET, opts.service or SERVICE
    log = Pyjo.Log.new()
    storage = Pyjo.GCP.Client.new(service='storage')
    run = Pyjo.GCP.Client.new(service='run', credentials=storage.credentials)

    archive = upload(storage, bucket, Pyjo.File.path(args[0]).slurp())
    log.info(f'[source] gs://{bucket}/{archive["name"]} {archive["size"]} bytes')
    source = {'bucket': bucket, 'object': archive['name'], 'generation': archive['generation']}
    code = {
        'image': 'scratch',
        'baseImageUri': BASE_IMAGE,
        'sourceCode': {'cloudStorageSource': source},
        'command': COMMAND[:1],
        'args': COMMAND[1:],
    }

    state = run.call(Pyjo.GCP.Call.new('GET', f'/v2/{service}'))
    generation, template = int(state['generation']), state['template']
    container = template['containers'][0]

    # The same code makes no new generation
    if any(container.get(name) != value for name, value in code.items()):
        # The whole template, as a mask of the update does not take the list containers apart, but the name of the
        # revision, if it has any, which a new one cannot have again
        template.pop('revision', None)
        container.update(code)
        body = {'template': template, 'etag': state['etag']}
        run.call(Pyjo.GCP.Call.new('PATCH', f'/v2/{service}', body, query={'updateMask': 'template'}))
        generation += 1

    state = updated(run, service, generation)
    log.info(f'[revision] {state["latestReadyRevision"].rpartition("/")[2]}')


if __name__ == '__main__':
    main(sys.argv[1:])

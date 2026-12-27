# Agent Guide: pyjoyment.dev

## Overview

The repository is the website of Pyjoyment, `pyjoyment.dev`: an application
of Pyjoyment, its static files and its dynamic pages, which runs as an event
function of AWS Lambda behind CloudFront, the echo of WebSockets at
`wss://pyjoyment.dev/echo`, which runs on Cloud Run behind the same CloudFront,
and the OpenTofu of their infrastructure. It is not a distribution: it installs nothing of its own. The
conventions are those of Pyjoyment: read its `AGENTS.md` in the checkout next
to this one, `../Pyjoyment/AGENTS.md`.

## Layout

- `site/`: the application, and only the application, as
  `generate lambda-zip` puts every file of the current directory into
  `function.zip`, but the hidden ones, `__pycache__` and `dist`. It is a
  project of uv of its own, with `pyproject.toml` and `uv.lock`, which the
  generator reads in the directory of the application, so the tests, the
  configuration of the linters and the infrastructure are outside of it.
- `echo/`: the echo of WebSockets, an application and a project of uv of its
  own, as `generate cloud-run-source` puts every file of the current directory
  into its archive too.
- `t/`: the tests.
- `tofu/`: the infrastructure.
- `deploy.py` and `deploy_echo.py`: the deployments of the function and of the
  echo, outside of `site/`, so that they are not in the function.

The configuration of ruff and pyright is in the root of the repository, in
`ruff.toml` and `pyrightconfig.json`, for `site/` and `t/` alike: ruff skips a
`pyproject.toml` without `[tool.ruff]`, as the one of `site/`, and
`pyrightconfig.json` names the environment of `uv sync` of `site/`. The
commands of uv take the project of `site/` with `--project site` from the root,
or run in `site/`.

## The Application

`site/app.py` is a script of `Pyjoyment.Lite`, whose last line,
`handler = app.start()`, is the handler `app.handler` of the function and runs
the command of its arguments otherwise, as `daemon`.

CloudFront caches what the application says with `Cache-Control`, and nothing
else. In the mode `production`, the one of the function, the static files,
with `cache_control` of `Pyjoyment.Static`, also in a `304`, and the pages of
the showcase, after they are rendered, so that the page of an exception is not
cached, give `public, max-age=3600,
s-maxage=604800`: a week of CloudFront, which the invalidation of `/*` of each
deployment ends, and an hour of the browsers, which it does not reach. In
another mode, as the development of `daemon` and `reload`, they give
`no-cache`, so that a change is seen at once. A response of an action without
the header, as `/hello`, is not cached in any mode.

### The Showcase

The page is a showcase of Pyjoyment: the buttons of the features and of the
roles, a scenario of the feature and the role, and the tabs of the files of
the scenario. `site/examples/catalog.yaml` lists the features, the roles and
the scenarios of each feature and role, and the files of a scenario are in
`site/examples/<feature>/<role>/<scenario>/`. One role at a time, without the
pairs of roles, as a scenario of two roles mixes two examples in one. A
scenario without its directory is shown as coming soon, and a feature or a
role that leads to no scenario is dimmed. The application reads the catalog
and the files at its start, and fails on a feature or a role of the catalog
that is not one of its lists, or a file of `files` that is missing.

Each selection is a page of its own, `/http`, `/server`, `/http/server`,
`/http/server/lambda`, rendered by `page` of `site/app.py`, so the page works
without JavaScript and a test reads it as any page. A button selects its
feature or role in place of the one selected, and the one selected unselects
it. `public/js/site.js` swaps `<main>` with the one of the page of a link
instead of loading it, and draws the link between the selected feature and
role in SVG. The footer is outside of `<main>`, so it stays as the script
swaps the page, and its badges, `BADGES` of `site/app.py`, are the images of
shields.io. The other files of another host are those of Google Tag Manager,
`GTM-5NGTPTM6`, which the layout loads in the mode `production` only, so that
the development and the tests of the server send nothing to Google Analytics.
A swap of `<main>` is a change of the history of the browser, not a load of a
page, which the container of GTM counts as a page view only with a trigger of
the changes of the history, or the enhanced measurement of GA4 that has one.

The joystick of the logo is a button over the image, hidden without JavaScript,
which sends an echo to `wss://pyjoyment.dev/echo`, also in development: the
message is the side that the stick leans to once it comes back. The stick
stands upright until then, and goes back without an answer. The script puts
`public/img/joystick.svg`, the joystick cut out of the logo of Pyjoyment, at its
size and place there, into the button, as the style of the page does not reach
the parts of an `<img>`, and `.stick` of `site.css` leans it. The connection
closes ten seconds after the last echo, as Cloud Run bills the instance as long
as one is open. A swap of `<main>` keeps the logo.

Each response, of a page, of a static file and of an error alike, has the
headers of the plugin `SecurityHeaders` of `site/app.py`, which CloudFront
keeps with the response: `Content-Security-Policy` and `Permissions-Policy`
of the site, `Strict-Transport-Security` of a year for the host alone, as
CloudFront redirects HTTP to HTTPS anyway, and the defaults of the plugin.
The policy has no reports, as the distribution takes no `POST`. The page of
not found of Pyjoyment has its inline script and style with the nonce of the
plugin, which gives the response `Cache-Control: private`. The site has no
inline script nor style, whose nonce would keep its pages out of the cache:
the snippet of GTM is
`public/js/gtm.js`, loaded before the async `gtm.js`, and a template takes no
`<script>` without `src`, no `<style>` and no attribute `style`, which the tests
check. Its hosts of Google are those that Google gives for GTM with GA4: a tag
of the container of another kind, as a Custom HTML or Google Signals, needs
its hosts too, or it is blocked. The policy is the same in every mode, so that
a violation of the site is seen in development, where GTM is not loaded.
`Permissions-Policy` disables the features that the site does not use, but
`clipboard-write` of the button Copy, and names only the features that Chrome
knows, as it logs an error for each other one, and a feature that Chrome
removes, as `browsing-topics` of the Topics API, goes too.

The examples are scripts, and ruff checks them with the exceptions of the
scripts of `Pyjoyment.Lite` and of the tests, but pyright does not, with
`ignore` of `pyrightconfig.json`, as they import libraries that the
environment of `site/` does not have, as Django, Flask, Pyjo-GCP or Pyjo-MCP.
The site runs on the Pyjoyment of `uv.lock`, a release of PyPI, while the
examples, which the site shows and does not run, may describe the next
release before it.
`site/pyproject.toml` names its exact version, `Pyjoyment==`, so that a new
Pyjoyment comes to the site with the pull request of Renovate for it only: with
`>=`, a lock file maintenance, which merges itself, would move `uv.lock` and
deploy it.
A file whose real name is hidden, as `.mcp.json`, is in the directory of its
scenario without its dot, with its real name as its `title` in the catalog,
as `list_tree` and `generate lambda-zip` leave the hidden files out. `t/examples.py` compiles each
example of Python without running it, as most of them need a cloud or another
server, so an example that a test cannot run is still Python. highlight.js is in
`public/vendor/highlight.js`, as its release minified it, which `biome.jsonc`
leaves out, with the languages that its common build does not have in
`languages/`, which the layout loads. `LANGUAGES` of `site/app.py` gives the
language of a file by its name or its extension, and `language` of a file in
the catalog the one that neither tells, as `nginx` for `nginx.conf`.
HCL of the files `.tf`, which highlight.js has not, is the grammar of
`public/js/hcl.js`, of this site, instead of a third-party one.

The function gets the requests with the host of its Function URL, not
`pyjoyment.dev`, as the Function URL takes the requests of its own host only,
so the application makes relative URLs, as `url_for` does by default, and not
absolute ones of the host of the request.

The distribution takes `GET`, `HEAD` and `OPTIONS` only. The origin access
control of a Function URL takes a request with a body only with the SHA-256
of the body in `x-amz-content-sha256`, which the client computes, so a form or
an API that posts needs another way before the distribution takes `POST`.

## The Echo

`echo/app.py` sends each message of a WebSocket back as it is. It runs on Cloud
Run, as a Function URL has no WebSockets, and CloudFront passes `/echo` on to
it, so that the domain and the certificate are the ones of the site.

Anybody can connect, and Google Cloud and CloudFront bill what the echo sends
back, so its limits are those of the costs: `MAX_MESSAGE` of a message,
`MAX_RATE` of the frames of all the clients of an instance, over which the one
that sends is closed with 1013, a minute of inactivity, the `timeout` of Cloud
Run, which ends each connection, and two instances. The rate counts in the
process, so the service runs one worker, `PYJO_WORKERS=1`. The echo does not take
`permessage-deflate`, so that a small frame is not a big message.

The route of `GET`, the page of the URL in a browser, is after the WebSocket,
as it takes a handshake too, as in Mojolicious.

The probes are at `/health/live` and `/health/ready`, as Cloud Run keeps some
paths that end with `z` for itself. The service has no liveness probe, as the
manager of prefork replaces a worker that hangs.

## Metrics

The metrics of each side go to the monitoring of its cloud, with a dashboard of
`tofu/dashboards.tf`, next to the metrics that the cloud has itself.

The plugin CloudWatch of Pyjo-AWS writes the duration of the requests to the
log of the function, of which CloudWatch makes metrics, in the namespace
`pyjoyment.dev`, and does nothing outside of Lambda. Its only dimension is
`http.route`, as CloudWatch charges for each combination of the values, and the
routes are few; the errors are in the metrics of CloudFront and of Lambda. The
function sees only the requests that CloudFront does not have in its cache.
Pyjo-AWS is a dependency of `site/`, for a `function.zip` with Pyjoyment of its
own, while the layer of Pyjoyment has it too, and is the one that Python takes,
as the package `Pyjo` is there.

The echo sends its metrics with the plugin OpenTelemetry to the Telemetry API of
Google Cloud, when `OTEL_EXPORTER_OTLP_ENDPOINT` is set, as `tofu/echo.tf` does:
`echo.connections`, `echo.messages` and `echo.rejected`, and those of Pyjoyment
and of the process. An instance has its CPU as long as a WebSocket is open, so
its exports come on time, and the last one is of its stop, in the 10 seconds of
Cloud Run, which `PYJO_GRACEFUL_TIMEOUT` and `OTEL_EXPORTER_OTLP_TIMEOUT`
share. Without the reader of the plugin, the instruments cost nothing.

## Building

`generate lambda-zip --function-only` writes `site/dist/function.zip`, the
application without Pyjoyment, which the public layer of
Pyjoyment-Lambda-Layers of the Pyjoyment of `uv.lock` gives the function, for
the runtime of Python of Lambda, as the workflow Build does:

```sh
mise exec -- uv run --directory site python app.py generate lambda-zip --arch arm64 --runtime python3.15 --function-only --compress public --compress-encoding br --compress-encoding gzip
```

The runtime, `python3.15`, and the architecture, `arm64`, are the same in the
workflow and in `tofu/`. `--compress` writes the precompressed variants of
the static files, which `Pyjoyment.Static` serves with
`Vary: Accept-Encoding`, of `public/`. The resources of Pyjoyment, as the
logo, are in the layer, which has no precompressed variants, so CloudFront
compresses them with its `compress`. `--compress-encoding`
takes `.br` and `.gz` only, as CloudFront forwards `Accept-Encoding`
normalized to `br` and `gzip`, so a `.zst` would never be served through it.
The `.br` needs the command `brotli`, which the workflow installs if the
runner has none, and without which the generator fails, instead of giving
`.gz` to a client of brotli, which CloudFront, whose `compress` takes only a
response without `Content-Encoding`, does not compress again.

## Deployment

The job Deploy Site of the workflow Build deploys the build of a push to
`main`, or of a dispatch on `main`, with `deploy.py`, in the environment
`production`, which takes `main` only and waits for no approval, as the code on
`main` comes through pull requests:

```sh
AWS_PROFILE=<profile> mise exec -- uv run --project site python deploy.py --distribution E3L54LJQ60FS5U site/dist/function.zip
```

`deploy.py` calls the APIs of AWS with `Pyjo.AWS.Client` of Pyjo-AWS, as
Pyjoyment-Lambda-Layers does, instead of the AWS CLI. It takes the credentials that the AWS CLI finds, of the
environment, which `aws-actions/configure-aws-credentials` sets, or of a
profile.

For a `function.zip` of `--function-only`, `deploy.py` gives the function the
layer of the Pyjoyment of `uv.lock`, by its name in the index of the latest
release of Pyjoyment-Lambda-Layers, as `pyjoyment-0_5_0-python3_15` for the runtime of
the function, not the alias of the latest Pyjoyment, `pyjoyment-python3_15`,
which the first apply of `tofu/` takes: a bump of Pyjoyment in `uv.lock`
before its layers are released
fails the deployment, instead of running the application on another
Pyjoyment. The index has the layers of its release only, so a `uv.lock` of an
older Pyjoyment fails too. The layer goes before the code, as the code of a
newer Pyjoyment needs its layer, where a newer layer runs the code of the one
before, and each update waits until `LastUpdateStatus` of the function is
`Successful`, as Lambda takes no other update before.

A `function.zip` with Pyjoyment of its own, of `--no-layer`, as of a revision
of main before its release, which no layer has, goes first, and the function
loses its layer after, as the code before needs it.

The deployment invalidates `/*` of the distribution at last, the files of
`public/` that CloudFront keeps for an hour, which is one path of the free
thousand of a month.

The echo has no image, as the function has none: `generate cloud-run-source`
writes `echo/dist/source.tar.gz`, the application with Pyjoyment, which Cloud
Run runs on its own base image of Python, whose security updates it applies
itself. The job Build builds the archive next to `function.zip`, and tests a
server of it with `t/echo_online.py`. On `main`, the job Deploy Echo runs
`deploy_echo.py`, which uploads the archive to its bucket and gives it to the
service with `Pyjo.GCP.Client` of Pyjo-GCP, with the base image and the
command, and waits until the new revision is ready, as the state of the service
says, since the operations of Cloud Run are of the project, which the service
account of the deployment does not read. A new revision closes the WebSockets,
so a change of the site must not make one: the archive of the same echo is the
same file in each run of the workflow, and `deploy_echo.py` leaves a service
that has it as it is. An archive that is built elsewhere has other bytecode,
and a deployment of it by hand makes a new revision. The version of Python of
`BASE_IMAGE` of the script and of `--python` in the workflow is the same. No
secret of GitHub has a key: `google-github-actions/auth` writes the
configuration of Workload Identity Federation, with which Pyjo-GCP exchanges
the OIDC token of the job for the one of the service account.

## The Infrastructure

`tofu/` is the infrastructure of the account `959435416781`, in `us-east-1`,
as CloudFront takes its certificate from there only: the function, its role
and its log group, its Function URL, the CloudFront distribution with its
origin access control and its cache policy, the certificate of ACM, the role
of the deployment, and the zone of `pyjoyment.dev` in Cloudflare with its
records. It is applied by hand, never by CI, with the profile of the variable
`aws_profile` of `tofu/terraform.tfvars`, or the credentials of `AWS_PROFILE`
without it, and `allowed_account_ids` of the provider stops a profile of
another account before it changes anything:

```sh
cd tofu
mise exec -- tofu init
mise exec -- tofu plan -out=tfplan
mise exec -- tofu apply tfplan
```

The backend takes `aws_profile` too, as OpenTofu evaluates the variables in
the block `backend` since 1.8, so that `init` reads the state with the same
profile. A change of `aws_profile` changes the configuration of the backend,
which `init` takes again with `-reconfigure`.

The state is in the bucket of the state of Pyjoyment-Lambda-Layers,
`pyjoyment-tofu-state-959435416781`, under the key
`pyjoyment.dev/terraform.tfstate`.

The token of the API of Cloudflare is the variable `cloudflare_api_token` in
`tofu/terraform.tfvars`, which git ignores, with the ID of the account of
Cloudflare in `cloudflare_account_id`. It has `Zone:Edit`, for the zone, and
`Zone:DNS:Edit`, for its records, of all the zones of the account, as a token
of one zone is bound to its ID: it does not create the zone, nor see the one
that replaces it, of another ID.

The zone is a resource, not a data source, as Cloudflare deletes a zone whose
domain does not delegate to it for some days, as when the registrar holds the
domain: the plan then creates it again, instead of failing on its lookup. A new
zone may have other name servers, of the output `name_servers`, which the
registration of Cloud Domains of the project `test-project-379212` takes by
hand. A zone that exists and is not in the state is imported first, with
`tofu import cloudflare_zone.site <zone-id>`. `prevent_destroy` keeps a plan
from deleting it.

The records point at CloudFront without the proxy of Cloudflare, as the
distribution is the CDN, and the one of the apex is a CNAME, which Cloudflare
flattens.

The Function URL has `authorization_type = "AWS_IAM"` and takes only the
requests that the distribution signs with its origin access control, which
the function allows with both actions that a Function URL needs,
`lambda:InvokeFunctionUrl` and `lambda:InvokeFunction` of the Function URL, for
the ARN of the distribution only, so nobody passes by the distribution. The
origin request policy is the managed one of all the headers of the viewer but
`Host`, which the Function URL needs to be its own.

The configuration creates the function with the first build of
`site/dist/function.zip`. A deployment of the application changes the code and
the layer of the function outside of OpenTofu, which ignores them, so that a
plan needs no build and does not take a deployment back.

A document of a policy takes no attribute of another resource, as in
Pyjoyment-Lambda-Layers: such a value is unknown until the apply, and the plan
shows the document as `(known after apply)` instead of its statements. The
documents build the ARNs from the account and the name of the function
instead, and the role of the deployment invalidates every distribution of the
account, which has this one only, as the ID of a distribution is unknown until
it is created.

The role `pyjoyment-dev-deploy` of the deployment is assumed by the jobs of
the environment `production` of this repository only, with the immutable
subject of its OIDC tokens, with the IDs of its owner and of itself,
`repo:pyjoyment@351424207/pyjoyment.dev@1448381496`, so that a repository of
the same name made anew does not get the role. The OIDC provider of GitHub is
the one of the account, of Pyjoyment-Lambda-Layers, which manages it, as an
account has one provider of a URL.

`echo.tf` is the skeleton of the echo in the project `pyjoyment` of Google Cloud,
in `us-east1`, with the Application Default Credentials of whoever applies
it: the APIs, the bucket of the archives, the service of Cloud Run, and Workload
Identity Federation of GitHub Actions. The configuration creates the service
with an image of Google, which answers each path, also the one of the startup
probe, and the job Deploy Echo changes the code, which OpenTofu ignores, as the
one of the function. So the configuration is applied before the first deployment
of the echo, whose job fails without the service. The provider is
`google-beta`, as an archive in the place of an image is a preview of Cloud Run,
and the provider without it would take the archive away with a change of the
service.

`max_instance_count` is the one of the service, not of its template, which
counts for each revision apart. The service takes the requests of anybody, also
at its own URL of `run.app`, as CloudFront has no identity of Google, and the
echo has nothing to protect. The provider of the pool takes the tokens of the
owner of the repository only, by its ID, and the service account of the
deployment the subject of the environment `production` only, as the role of
AWS.

## Tests

The tests are scripts of `Pyjo.Test` in `t`, which `Pyjo.Prove` runs, on the
reactor of asyncio and on the one of poll, in the development mode of Python,
as the workflow Tests does:

```sh
PYTHONDEVMODE=1 mise exec -- uv run --project site python -m Pyjo.Prove -l --capture-stderr -r t
PYJO_REACTOR=Pyjo.Reactor.Poll PYTHONDEVMODE=1 mise exec -- uv run --project site python -m Pyjo.Prove -l --capture-stderr -r t
```

`t/site.py` runs the application as a server, and as the function with the
events of a Function URL, with `Pyjo.App.Lambda`, as Lambda runs it.
`t/echo.py` runs the echo as a server, and `t/echo_online.py` tests one that
runs already, as the one of its archive, or the service, at `ECHO_URL`:

```sh
ECHO_URL=wss://pyjoyment.dev/echo mise exec -- uv run --project site python -m Pyjo.Prove -l -v t/echo_online.py
```

## Development

```sh
mise install
mise exec -- uv sync --project site
```

Trunk checks the files with the linters of Pyjoyment, from
`.trunk/trunk.yaml`:

```sh
trunk check --all --no-fix
```

actionlint is the one of the maintained fork kjanat/actionlint, as in
Pyjoyment: `downloads` in `.trunk/trunk.yaml` replaces the URLs of the plugin
with those of the fork, whose files have the same names.

Biome formats and lints CSS, HTML, JSON, Markdown and YAML, with
`biome.jsonc`, and yamllint checks what Biome does not, as the duplicated
keys. The version of Biome is the pinned one of `.trunk/trunk.yaml`, where `!`
keeps it from `trunk upgrade`, and which Renovate bumps: the repository has no
`package.json`. The workflow Biome Migrate migrates `biome.jsonc` and formats
the files on the branch of Renovate, as in Pyjoyment, whose `AGENTS.md` says
why.

shellcheck and shfmt check the scripts of the shell, and hadolint the
`Dockerfile` of the examples, with `.shellcheckrc`, `.editorconfig` and
`.hadolint.yaml` in the root of the repository, where the extensions of the
editors find them, not in `.trunk/configs`, where `trunk upgrade` puts the
configuration of a linter that it enables. The scripts of the examples are
commands to type in bash, without a shebang, so `.shellcheckrc` names the
shell and leaves out the checks that do not fit such commands, as a `cd`
without `|| exit`, whose exit would close the shell of the user. shfmt runs
without flags, by its definition in `.trunk/trunk.yaml`, as it ignores
`.editorconfig` with any of them, and keeps the space of `> file` with
`space_redirects`. A placeholder of an example that the shell would read as a
redirection, as `<url-id>`, is quoted, or shfmt splits it.

tflint is disabled in Trunk: its init of the plugins in the cache of Trunk
failed in CI with `text file busy`, and `tofu/` is a few resources, reviewed
with their plan. It would need its configuration in the root of the
repository again, `.tflint.hcl`, which a definition of tflint in
`.trunk/trunk.yaml` names in `TFLINT_CONFIG_FILE`, and `GITHUB_TOKEN` in
Trunk Check, as `tflint --init` downloads the plugins from the releases of
GitHub, whose API limits the requests without a token.

OpenTofu has one version, of `mise.toml` and of the linter `tofu` of
`.trunk/trunk.yaml`, where `!` keeps it from `trunk upgrade`: Renovate bumps
both in one pull request, by the group `opentofu` of `.renovaterc.json`.

Renovate does not bump the providers of `tofu/` nor its `required_version`,
as the configuration is applied by hand: the providers and their lock are
upgraded when it is applied.

The workflows that start the checks of a commit of the token of a workflow, as
Automated trunk upgrade and Biome Migrate, start every check that the ruleset
of `main` requires: a new required check is added to them too.

## Security

Never read, display, reference, or include the contents of the following
files:

- `.env`, `.env.*`, `.envrc`
- `.pypirc`
- `*.tfvars`, as `tofu/terraform.tfvars` with the token of Cloudflare
- `*.jks`, `*.keystore`, `*.p12`, `*.pfx`, `*.pem`, `*.key`

The same list is git-ignored in `.gitignore`, and the rules of
`permissions.deny` of `.claude/settings.json` enforce it for Claude Code, as
in Pyjoyment: change all three together.

## Commits and Pull Requests

As in Pyjoyment: short subjects in the style of the history, mechanical and
functional changes in separate commits, and a pull request with a validation
checklist, checked only once verified.

[![Home](https://img.shields.io/badge/%F0%9F%8F%A0-Pyjoyment-02a7a0)](https://pyjoyment.dev/)
[![License](https://img.shields.io/github/license/pyjoyment/pyjoyment.dev.svg)](https://github.com/pyjoyment/pyjoyment.dev/blob/main/LICENSE)
[![Tests](https://github.com/pyjoyment/pyjoyment.dev/actions/workflows/tests.yaml/badge.svg?branch=main)](https://github.com/pyjoyment/pyjoyment.dev/actions/workflows/tests.yaml)
[![Trunk Check](https://github.com/pyjoyment/pyjoyment.dev/actions/workflows/trunk-check.yaml/badge.svg?branch=main)](https://github.com/pyjoyment/pyjoyment.dev/actions/workflows/trunk-check.yaml)

# pyjoyment.dev

The website of [Pyjoyment](https://github.com/pyjoyment/Pyjoyment), at
<https://pyjoyment.dev>: an application of Pyjoyment that runs as a function of
AWS Lambda behind CloudFront, with its static files and its dynamic pages.

## Running locally

The application is `site/app.py`, a script of `Pyjoyment.Lite`, with its
templates in `site/templates` and its static files in `site/public`:

```sh
uv run --directory site python app.py daemon
```

It listens on <http://127.0.0.1:3000>. The tests run it as a server and as the
function of Lambda:

```sh
uv run --project site python -m Pyjo.Prove -l -r t
```

The echo of WebSockets, `wss://pyjoyment.dev/echo`, is an application of its
own, `echo/app.py`:

```sh
uv run --directory echo python app.py daemon
```

## Building the function

`generate lambda-zip` writes `site/dist/function.zip`, with the application
alone, for the public layer of Pyjoyment of
[Pyjoyment-Lambda-Layers](https://github.com/pyjoyment/Pyjoyment-Lambda-Layers):

```sh
uv run --directory site python app.py generate lambda-zip --arch arm64 --runtime python3.15 --function-only
```

## Deployment

A push to `main` builds the function and deploys it, with the role of the
environment `production`. `deploy.py` deploys a build by hand too:

```sh
AWS_PROFILE=<profile> uv run --project site python deploy.py --distribution E3L54LJQ60FS5U site/dist/function.zip
```

A change of `echo/` builds the archive of its source and deploys it to Cloud
Run, in the workflow Echo, without an image. By hand, with the credentials of
`gcloud auth application-default login`:

```sh
uv run --directory echo python app.py generate cloud-run-source --python 3.15
uv run --project site python deploy_echo.py echo/dist/source.tar.gz
```

## Infrastructure

`tofu/` creates the function, its Function URL, the CloudFront distribution,
the certificate, and the zone of the domain in Cloudflare with its records. It
needs a profile of AWS of the account `959435416781`, and a token of the API of
Cloudflare with the ID of its account, in `tofu/terraform.tfvars`:

```hcl
cloudflare_api_token  = "..."
cloudflare_account_id = "..."
aws_profile           = "<profile>"
```

The echo is in the project `pyjoyment` of Google Cloud, with the credentials of
`gcloud auth application-default login`.

Without `aws_profile`, the profile is the one of `AWS_PROFILE`. The first
apply takes the function of the build above:

```sh
tofu -chdir=tofu init
tofu -chdir=tofu plan -out=tfplan
tofu -chdir=tofu apply tfplan
```

## License

Artistic License 2.0.

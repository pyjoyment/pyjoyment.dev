terraform {
  # use_lockfile of the backend s3
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.0"
    }
    google-beta = {
      source  = "hashicorp/google-beta"
      version = "~> 8.0"
    }
    http = {
      source  = "hashicorp/http"
      version = "~> 3.0"
    }
  }

  # The bucket of the state of Pyjoyment-Lambda-Layers, of the same account, with a key of its own
  backend "s3" {
    bucket       = "pyjoyment-tofu-state-959435416781"
    key          = "pyjoyment.dev/terraform.tfstate"
    region       = "us-east-1"
    profile      = var.aws_profile
    use_lockfile = true
  }
}

# us-east-1 for everything, as CloudFront takes its certificate from there only
provider "aws" {
  region  = "us-east-1"
  profile = var.aws_profile

  # A profile of another account fails before it changes anything
  allowed_account_ids = [local.account_id]

  default_tags {
    tags = {
      Repository = local.repository
    }
  }
}

provider "cloudflare" {
  api_token = var.cloudflare_api_token
}

# With the Application Default Credentials, as of gcloud auth application-default login
provider "google-beta" {
  project = local.project
  region  = local.region

  default_labels = {
    repository = "pyjoyment-dev"
  }
}

locals {
  account_id = "959435416781"
  repository = "pyjoyment/pyjoyment.dev"
  domain     = "pyjoyment.dev"
  name       = "pyjoyment-dev"

  # The project of Google Cloud of the echo, and its region
  project = "pyjoyment"
  region  = "europe-west1"

  # The immutable subject of the OIDC tokens of the repository, with the IDs of its owner and of itself, as
  # sub_claim_prefix of `gh api repos/pyjoyment/pyjoyment.dev/actions/oidc/customization/sub` gives it
  subject = "repo:pyjoyment@351424207/pyjoyment.dev@1448381496"
}

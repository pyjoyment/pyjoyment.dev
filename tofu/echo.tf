# The echo of WebSockets of wss://pyjoyment.dev/echo, on Cloud Run, as a function of AWS Lambda has no WebSockets

resource "google_project_service" "echo" {
  for_each = toset(["artifactregistry", "iam", "iamcredentials", "run", "sts"])

  service            = "${each.key}.googleapis.com"
  disable_on_destroy = false
}

resource "google_artifact_registry_repository" "echo" {
  repository_id = local.name
  format        = "DOCKER"
  description   = "The images of the echo of ${local.domain}"

  # The image of the service and the ones before it
  cleanup_policies {
    id     = "delete"
    action = "DELETE"

    condition {
      tag_state = "ANY"
    }
  }

  cleanup_policies {
    id     = "keep"
    action = "KEEP"

    most_recent_versions {
      keep_count = 3
    }
  }

  depends_on = [google_project_service.echo]
}

# Without any role, as the application calls no API of Google Cloud
resource "google_service_account" "echo" {
  account_id   = "${local.name}-echo"
  display_name = "The echo of ${local.domain}"

  depends_on = [google_project_service.echo]
}

# The skeleton of the service, with an image of Google in the place of the application, which answers each path. A
# deployment of the workflow Echo changes the image without OpenTofu, which ignores it, as the code of the function
resource "google_cloud_run_v2_service" "echo" {
  name     = "${local.name}-echo"
  location = local.region
  ingress  = "INGRESS_TRAFFIC_ALL"

  # Anybody, as CloudFront has no identity of Google
  invoker_iam_disabled = true

  # The limit of the costs, for all the revisions together
  scaling {
    max_instance_count = 2
  }

  template {
    service_account = google_service_account.echo.email
    timeout         = "600s"

    # A WebSocket is a request as long as it is open
    max_instance_request_concurrency = 250

    containers {
      image = "us-docker.pkg.dev/cloudrun/container/hello"

      resources {
        # The CPU only while a request is open
        cpu_idle          = true
        startup_cpu_boost = true

        limits = {
          cpu    = "1"
          memory = "512Mi"
        }
      }

      # The log of JSON, which Cloud Logging reads with its levels
      env {
        name  = "PYJO_LOG_FORMAT"
        value = "json"
      }

      startup_probe {
        period_seconds    = 1
        failure_threshold = 30

        http_get {
          path = "/health/ready"
        }
      }
    }
  }

  lifecycle {
    ignore_changes = [client, client_version, template[0].containers[0].image]
  }

  depends_on = [google_project_service.echo]
}

# The OIDC tokens of GitHub Actions of the owner of the repository, by its ID, as a name can be taken over
resource "google_iam_workload_identity_pool" "github" {
  workload_identity_pool_id = "github"
  display_name              = "GitHub Actions"

  depends_on = [google_project_service.echo]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github"
  display_name                       = "GitHub Actions"

  attribute_mapping   = { "google.subject" = "assertion.sub" }
  attribute_condition = "assertion.repository_owner_id == '351424207'"

  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

resource "google_service_account" "echo_deploy" {
  account_id   = "${local.name}-echo-deploy"
  display_name = "The deployment of the echo of ${local.domain}"

  depends_on = [google_project_service.echo]
}

# Impersonated by the jobs of the environment production of the repository only, as the role of AWS
resource "google_service_account_iam_member" "echo_deploy_github" {
  service_account_id = google_service_account.echo_deploy.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principal://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/subject/${local.subject}:environment:production"
}

# An image to the repository, and the service with it, which runs as its service account
resource "google_artifact_registry_repository_iam_member" "echo_deploy" {
  repository = google_artifact_registry_repository.echo.name
  location   = google_artifact_registry_repository.echo.location
  role       = "roles/artifactregistry.writer"
  member     = google_service_account.echo_deploy.member
}

resource "google_cloud_run_v2_service_iam_member" "echo_deploy" {
  name     = google_cloud_run_v2_service.echo.name
  location = google_cloud_run_v2_service.echo.location
  role     = "roles/run.developer"
  member   = google_service_account.echo_deploy.member
}

resource "google_service_account_iam_member" "echo_deploy_run" {
  service_account_id = google_service_account.echo.name
  role               = "roles/iam.serviceAccountUser"
  member             = google_service_account.echo_deploy.member
}

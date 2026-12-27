# The echo of WebSockets of wss://pyjoyment.dev/echo, on Cloud Run, as a function of AWS Lambda has no WebSockets

resource "google_project_service" "echo" {
  provider = google-beta
  for_each = toset(["iam", "iamcredentials", "monitoring", "run", "storage", "sts", "telemetry"])

  service            = "${each.key}.googleapis.com"
  disable_on_destroy = false
}

# The archives of "generate cloud-run-source", in the region of the service, which takes them from there. The names of
# the buckets are the same for all projects
resource "google_storage_bucket" "echo" {
  provider = google-beta

  name                        = "${local.project}-${local.name}-echo"
  location                    = local.region
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"

  depends_on = [google_project_service.echo]
}

# The identity of the application, whose roles only write metrics
resource "google_service_account" "echo" {
  provider = google-beta

  account_id   = "${local.name}-echo"
  display_name = "The echo of ${local.domain}"

  depends_on = [google_project_service.echo]
}

resource "google_project_iam_member" "echo" {
  provider = google-beta
  for_each = toset(["roles/serviceusage.serviceUsageConsumer", "roles/telemetry.metricsWriter"])

  project = local.project
  role    = each.value
  member  = google_service_account.echo.member
}

# The skeleton of the service, with an image of Google in the place of the application, which answers each path. A
# deployment of the workflow Build gives it the archive, with the base image and the command that run it, without
# OpenTofu, which ignores them, as the code of the function. The archive in the place of an image is a preview of Cloud
# Run, which only the beta provider has: the other one would take it away with a change of the service
resource "google_cloud_run_v2_service" "echo" {
  provider = google-beta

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

      env {
        name  = "PYJO_MODE"
        value = "production"
      }

      # One worker, as the limits of the application are those of its process
      env {
        name  = "PYJO_WORKERS"
        value = "1"
      }

      # The graceful stop and the last export of the metrics after it, in the 10 seconds that Cloud Run gives an instance
      # to stop
      env {
        name  = "PYJO_GRACEFUL_TIMEOUT"
        value = "4"
      }

      env {
        name  = "OTEL_EXPORTER_OTLP_TIMEOUT"
        value = "4000"
      }

      env {
        name  = "OTEL_EXPORTER_OTLP_ENDPOINT"
        value = "https://telemetry.googleapis.com"
      }

      # The label "job" of the metrics
      env {
        name  = "OTEL_SERVICE_NAME"
        value = "${local.name}-echo"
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
    ignore_changes = [
      client,
      client_version,
      template[0].containers[0].args,
      template[0].containers[0].base_image_uri,
      template[0].containers[0].command,
      template[0].containers[0].image,
      template[0].containers[0].source_code,
    ]
  }

  depends_on = [google_project_service.echo]
}

# The OIDC tokens of GitHub Actions of the owner of the repository, by its ID, as a name can be taken over
resource "google_iam_workload_identity_pool" "github" {
  provider = google-beta

  workload_identity_pool_id = "github"
  display_name              = "GitHub Actions"

  depends_on = [google_project_service.echo]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  provider = google-beta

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
  provider = google-beta

  account_id   = "${local.name}-echo-deploy"
  display_name = "The deployment of the echo of ${local.domain}"

  depends_on = [google_project_service.echo]
}

# Impersonated by the jobs of the environment production of the repository only, as the role of AWS
resource "google_service_account_iam_member" "echo_deploy_github" {
  provider = google-beta

  service_account_id = google_service_account.echo_deploy.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principal://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/subject/${local.subject}:environment:production"
}

# An archive to the bucket, and the service with it, which runs as its service account
resource "google_storage_bucket_iam_member" "echo_deploy" {
  provider = google-beta

  bucket = google_storage_bucket.echo.name
  role   = "roles/storage.objectUser"
  member = google_service_account.echo_deploy.member
}

resource "google_cloud_run_v2_service_iam_member" "echo_deploy" {
  provider = google-beta

  name     = google_cloud_run_v2_service.echo.name
  location = google_cloud_run_v2_service.echo.location
  role     = "roles/run.developer"
  member   = google_service_account.echo_deploy.member
}

resource "google_service_account_iam_member" "echo_deploy_run" {
  provider = google-beta

  service_account_id = google_service_account.echo.name
  role               = "roles/iam.serviceAccountUser"
  member             = google_service_account.echo_deploy.member
}

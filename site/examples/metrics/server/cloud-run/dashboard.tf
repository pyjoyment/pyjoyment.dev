# The dashboard of the metrics, for OpenTofu or Terraform

terraform {
  required_version = ">= 1.10"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 7.0"
    }
  }
}

provider "google" {
  project = "myproject"
}

# PromQL, with the names of OpenTelemetry in quotes, as they have dots, and the service in the label "job"
locals {
  charts = {
    "Orders per second, by status"        = "sum by (status) (rate({\"shop.orders\", job=\"shop\"}[$${__interval}]))"
    "95% of the requests, in s, by route" = "histogram_quantile(0.95, sum by (le, \"http.route\") (rate({\"http.server.request.duration_bucket\", job=\"shop\"}[$${__interval}])))"
  }
}

resource "google_monitoring_dashboard" "shop" {
  dashboard_json = jsonencode({
    displayName = "shop"
    gridLayout = {
      columns = 2
      widgets = [for title, query in local.charts : {
        title = title
        xyChart = {
          dataSets = [{
            plotType        = "LINE"
            timeSeriesQuery = { prometheusQuery = query }
          }]
        }
      }]
    }
  })
}

# The dashboard of the metrics, for OpenTofu or Terraform

terraform {
  required_version = ">= 1.10"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "eu-central-1"
}

# PromQL, with the names of OpenTelemetry in quotes, as they have dots, and the service in a label of the resource
locals {
  service = "\"@resource.service.name\"=\"shop\""

  charts = {
    "Orders per second, by status"        = "sum by (status) (rate({\"shop.orders\", ${local.service}}[5m]))"
    "95% of the requests, in s, by route" = "histogram_quantile(0.95, sum by (\"http.route\") (rate({\"http.server.request.duration\", ${local.service}}[5m])))"
  }
}

resource "aws_cloudwatch_dashboard" "shop" {
  dashboard_name = "shop"

  dashboard_body = jsonencode({
    widgets = [for title, query in local.charts : {
      type   = "chart"
      width  = 12
      height = 6
      properties = {
        view   = "line"
        title  = title
        region = "eu-central-1"
        data = {
          queries = [{ id = "a", type = "cloudwatch-metrics", language = "PromQL", query = query }]
        }
      }
    }]
  })
}

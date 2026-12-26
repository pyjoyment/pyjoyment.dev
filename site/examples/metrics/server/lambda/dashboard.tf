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

# A search finds the metrics of every value of the dimensions, in the namespace that app.py names
locals {
  charts = {
    "Orders, by status"                   = "SEARCH('{Shop,status} MetricName=\"shop.orders\"', 'Sum', 60)"
    "95% of the requests, in s, by route" = "SEARCH('{Shop,http.route,http.response.status_code} MetricName=\"http.server.request.duration\"', 'p95', 60)"
  }
}

resource "aws_cloudwatch_dashboard" "shop" {
  dashboard_name = "shop"

  dashboard_body = jsonencode({
    widgets = [for title, search in local.charts : {
      type   = "metric"
      width  = 12
      height = 6
      properties = {
        title   = title
        region  = "eu-central-1"
        metrics = [[{ expression = search, label = "" }]]
      }
    }]
  })
}

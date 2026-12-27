# The metrics of the site in CloudWatch: those of CloudFront and of Lambda, and those that the plugin CloudWatch of the
# application writes to the log of the function. The first three dashboards of an account are free
locals {
  cloudfront = ["DistributionId", aws_cloudfront_distribution.site.id, "Region", "Global"]
  lambda     = ["FunctionName", aws_lambda_function.site.function_name]

  aws_charts = [
    {
      title   = "Requests, of CloudFront"
      stat    = "Sum"
      metrics = [concat(["AWS/CloudFront", "Requests"], local.cloudfront)]
    },
    {
      title   = "Errors in percent of the requests, of CloudFront"
      stat    = "Average"
      metrics = [for metric in ["4xxErrorRate", "5xxErrorRate"] : concat(["AWS/CloudFront", metric], local.cloudfront)]
    },
    {
      title   = "Bytes, of CloudFront"
      stat    = "Sum"
      metrics = [for metric in ["BytesDownloaded", "BytesUploaded"] : concat(["AWS/CloudFront", metric], local.cloudfront)]
    },
    {
      title   = "Invocations of the function, of Lambda"
      stat    = "Sum"
      metrics = [for metric in ["Invocations", "Errors", "Throttles"] : concat(["AWS/Lambda", metric], local.lambda)]
    },
    {
      title   = "Duration of 95% of the invocations in milliseconds, of Lambda"
      stat    = "p95"
      metrics = [concat(["AWS/Lambda", "Duration"], local.lambda)]
    },
  ]

  # A search finds the metrics of every route; the one without a route is of the static files and of the pages not found
  aws_routes = [
    [{
      expression = "SEARCH('{${local.domain},http.route} MetricName=\"http.server.request.duration\"', 'p95', 300)"
      id         = "routes"
      label      = ""
    }],
    [local.domain, "http.server.request.duration", { label = "without a route" }],
  ]
}

resource "aws_cloudwatch_dashboard" "site" {
  dashboard_name = local.name

  dashboard_body = jsonencode({
    widgets = concat(
      [
        for i, chart in local.aws_charts : {
          type   = "metric"
          x      = i % 3 * 8
          y      = floor(i / 3) * 6
          width  = 8
          height = 6
          properties = {
            view    = "timeSeries"
            title   = chart.title
            region  = "us-east-1"
            period  = 300
            stat    = chart.stat
            metrics = chart.metrics
          }
        }
      ],
      [{
        type   = "metric"
        x      = 16
        y      = 6
        width  = 8
        height = 6
        properties = {
          view    = "timeSeries"
          title   = "Duration of 95% of the requests in seconds, by route"
          region  = "us-east-1"
          period  = 300
          stat    = "p95"
          metrics = local.aws_routes
        }
      }],
    )
  })
}

# The metrics of the echo in Cloud Monitoring: those of Cloud Run, and those that the plugin OpenTelemetry of the
# application sends. The names of OpenTelemetry have dots, so PromQL takes them in quotes inside the braces
locals {
  echo_job     = "job=\"${local.name}-echo\""
  echo_service = "monitored_resource=\"cloud_run_revision\", service_name=\"${local.name}-echo\""

  google_charts = [
    {
      title = "Open WebSockets"
      unit  = "1"
      query = "sum({\"echo.connections\", ${local.echo_job}})"
    },
    {
      title = "Messages per second, by type"
      unit  = "1/s"
      query = "sum by (type) (rate({\"echo.messages\", ${local.echo_job}}[$${__interval}]))"
    },
    {
      title = "WebSockets closed over the rate, per second"
      unit  = "1/s"
      query = "sum(rate({\"echo.rejected\", ${local.echo_job}}[$${__interval}]))"
    },
    {
      title = "Instances, of Cloud Run"
      unit  = "1"
      query = "sum by (state) (run_googleapis_com:container_instance_count{${local.echo_service}})"
    },
    {
      title = "Requests per second, of Cloud Run"
      unit  = "1/s"
      query = "sum by (response_code_class) (rate(run_googleapis_com:request_count{${local.echo_service}}[$${__interval}]))"
    },
    {
      title = "Bytes sent per second, of Cloud Run"
      unit  = "By/s"
      query = "sum by (kind) (rate(run_googleapis_com:container_network_sent_bytes_count{${local.echo_service}}[$${__interval}]))"
    },
    {
      title = "Memory of the workers"
      unit  = "By"
      query = "sum by (instance) ({\"process.memory.usage\", ${local.echo_job}})"
    },
    {
      title = "Billable time of the instances per second, of Cloud Run"
      unit  = "s/s"
      query = "sum(rate(run_googleapis_com:container_billable_instance_time{${local.echo_service}}[$${__interval}]))"
    },
  ]
}

resource "google_monitoring_dashboard" "echo" {
  provider = google-beta

  dashboard_json = jsonencode({
    displayName = "${local.name}-echo"
    mosaicLayout = {
      columns = 48
      tiles = [
        # Without a position of 0, which Cloud Monitoring does not keep, so that it would be a change of each plan
        for i, chart in local.google_charts : merge(
          { for name, value in { xPos = i % 2 * 24, yPos = floor(i / 2) * 16 } : name => value if value != 0 },
          {
            width  = 24
            height = 16
            widget = {
              title = chart.title
              xyChart = {
                dataSets = [{
                  plotType = "LINE"
                  timeSeriesQuery = {
                    prometheusQuery = chart.query
                    unitOverride    = chart.unit
                  }
                }]
              }
            }
          }
        )
      ]
    }
  })

  depends_on = [google_project_service.echo]
}

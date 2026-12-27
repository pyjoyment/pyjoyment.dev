output "url" {
  description = "The URL of the website"
  value       = "https://${local.domain}"
}

output "distribution_id" {
  description = "The ID of the distribution, for aws cloudfront create-invalidation"
  value       = aws_cloudfront_distribution.site.id
}

output "function_name" {
  description = "The name of the function, for aws lambda update-function-code"
  value       = aws_lambda_function.site.function_name
}

output "log_group" {
  description = "The log group of the function, for aws logs tail"
  value       = aws_cloudwatch_log_group.function.name
}

output "deploy_role" {
  description = "The role of the deployment of the environment production, for role-to-assume of the workflow Build"
  value       = aws_iam_role.deploy.arn
}

output "name_servers" {
  description = "The name servers of the zone in Cloudflare, for the registration of the domain in Cloud Domains"
  value       = cloudflare_zone.site.name_servers
}

output "echo_url" {
  description = "The URL of the service of Cloud Run, which CloudFront passes /echo on to"
  value       = google_cloud_run_v2_service.echo.uri
}

output "echo_deploy_service_account" {
  description = "The service account of the deployment of the echo, for service_account of the workflow Build"
  value       = google_service_account.echo_deploy.email
}

output "echo_identity_provider" {
  description = "The provider of the identities of GitHub Actions, for workload_identity_provider of the workflow Build"
  value       = google_iam_workload_identity_pool_provider.github.name
}

output "dashboards" {
  description = "The dashboards of the site in CloudWatch and of the echo in Cloud Monitoring"
  value = [
    "https://us-east-1.console.aws.amazon.com/cloudwatch/home?region=us-east-1#dashboards/dashboard/${aws_cloudwatch_dashboard.site.dashboard_name}",
    "https://console.cloud.google.com/monitoring/dashboards/builder/${basename(google_monitoring_dashboard.echo.id)}?project=${local.project}",
  ]
}

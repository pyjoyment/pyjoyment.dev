# The zone of the domain in Cloudflare, whose records point at CloudFront without the proxy of Cloudflare, as the
# distribution is the CDN. A resource, not a data source, so that a plan recreates a zone that Cloudflare has deleted
# instead of failing on its lookup
resource "cloudflare_zone" "site" {
  account = {
    id = var.cloudflare_account_id
  }
  name = local.domain
  type = "full"

  # The deletion of the zone takes the domain off the Internet
  lifecycle {
    prevent_destroy = true
  }
}

resource "aws_acm_certificate" "site" {
  domain_name       = local.domain
  validation_method = "DNS"

  lifecycle {
    create_before_destroy = true
  }
}

resource "cloudflare_dns_record" "validation" {
  for_each = {
    for option in aws_acm_certificate.site.domain_validation_options : option.domain_name => option
  }

  zone_id = cloudflare_zone.site.id
  name    = trimsuffix(each.value.resource_record_name, ".")
  type    = each.value.resource_record_type
  content = trimsuffix(each.value.resource_record_value, ".")
  ttl     = 1
  proxied = false
  comment = "Validation of the certificate of ACM, ${local.repository}"
}

resource "aws_acm_certificate_validation" "site" {
  certificate_arn         = aws_acm_certificate.site.arn
  validation_record_fqdns = [for record in cloudflare_dns_record.validation : record.name]
}

# A CNAME at the apex, which Cloudflare flattens
resource "cloudflare_dns_record" "site" {
  zone_id = cloudflare_zone.site.id
  name    = local.domain
  type    = "CNAME"
  content = aws_cloudfront_distribution.site.domain_name
  ttl     = 1
  proxied = false
  comment = "CloudFront, ${local.repository}"
}

data "aws_route53_zone" "main" {
  name = "example.com"
}

resource "aws_route53_record" "api" {
  zone_id = data.aws_route53_zone.main.zone_id
  name    = "api.example.com"
  type    = "CNAME"
  ttl     = 86400
  records = ["api-prod-1182736455.eu-west-1.elb.amazonaws.com"]
}

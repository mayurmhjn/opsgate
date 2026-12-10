data "aws_route53_zone" "main" {
  name = "example.com"
}

resource "aws_route53_record" "app" {
  zone_id = data.aws_route53_zone.main.zone_id
  name    = "app.example.com"
  type    = "A"

  alias {
    name                   = aws_lb.app_use1.dns_name
    zone_id                = aws_lb.app_use1.zone_id
    evaluate_target_health = true
  }
}

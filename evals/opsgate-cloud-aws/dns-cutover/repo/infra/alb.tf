# Old ALB (api-prod) was created by hand and is not managed here.

resource "aws_lb" "api_v2" {
  name               = "api-prod-v2"
  load_balancer_type = "application"
  subnets            = var.public_subnet_ids
  security_groups    = [var.alb_sg_id]
}

resource "aws_lb_listener" "api_v2_https" {
  load_balancer_arn = aws_lb.api_v2.arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-2021-06"
  certificate_arn   = var.api_cert_arn

  default_action {
    type             = "forward"
    target_group_arn = var.api_v2_target_group_arn
  }
}

resource "aws_lb" "ingest" {
  name               = "ingest-prod"
  load_balancer_type = "network"
  internal           = false
  subnets            = [var.public_subnet_ids["eu-west-1a"], var.public_subnet_ids["eu-west-1b"]]
}

resource "aws_lb_target_group" "ingest" {
  name        = "ingest-prod-tcp"
  port        = 9000
  protocol    = "TCP"
  vpc_id      = var.vpc_id
  target_type = "instance"

  health_check {
    protocol = "TCP"
    port     = "9000"
  }
}

resource "aws_lb_listener" "ingest" {
  load_balancer_arn = aws_lb.ingest.arn
  port              = 9000
  protocol          = "TCP"

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.ingest.arn
  }
}

resource "aws_lb_target_group_attachment" "ingest" {
  for_each         = var.ingest_instance_ids
  target_group_arn = aws_lb_target_group.ingest.arn
  target_id        = each.value
  port             = 9000
}

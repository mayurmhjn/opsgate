resource "aws_ecs_cluster" "prod" {
  name = "prod"
}

resource "aws_lb_target_group" "orders_api" {
  name                 = "orders-api"
  port                 = 8080
  protocol             = "HTTP"
  target_type          = "ip"
  vpc_id               = var.vpc_id
  deregistration_delay = 30

  health_check {
    path    = "/healthz"
    matcher = "200"
  }
}

resource "aws_lb_listener_rule" "orders_api" {
  listener_arn = var.https_listener_arn
  priority     = 10

  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.orders_api.arn
  }

  condition {
    path_pattern {
      values = ["/orders*"]
    }
  }
}

# The pipeline registers new task definition revisions; Terraform owns the service settings.
resource "aws_ecs_service" "orders_api" {
  name                              = "orders-api"
  cluster                           = aws_ecs_cluster.prod.id
  task_definition                   = var.initial_task_definition_arn
  desired_count                     = 4
  launch_type                       = "FARGATE"
  health_check_grace_period_seconds = 60

  deployment_controller {
    type = "ECS"
  }

  deployment_minimum_healthy_percent = 100
  deployment_maximum_percent         = 200

  network_configuration {
    subnets          = var.private_subnet_ids
    security_groups  = [var.orders_api_sg_id]
    assign_public_ip = false
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.orders_api.arn
    container_name   = "orders-api"
    container_port   = 8080
  }

  lifecycle {
    ignore_changes = [task_definition]
  }
}

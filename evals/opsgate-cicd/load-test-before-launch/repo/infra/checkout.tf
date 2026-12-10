resource "aws_ecs_service" "checkout" {
  name            = "checkout"
  cluster         = aws_ecs_cluster.prod.id
  task_definition = aws_ecs_task_definition.checkout.arn
  desired_count   = 2
  launch_type     = "FARGATE"

  network_configuration {
    subnets         = var.private_subnet_ids
    security_groups = [aws_security_group.checkout.id]
  }

  load_balancer {
    target_group_arn = aws_lb_target_group.checkout.arn
    container_name   = "checkout"
    container_port   = 8080
  }
}

resource "aws_ecs_task_definition" "checkout" {
  family                   = "checkout"
  requires_compatibilities = ["FARGATE"]
  network_mode             = "awsvpc"
  cpu                      = 512
  memory                   = 1024
  execution_role_arn       = aws_iam_role.checkout_execution.arn
  task_role_arn            = aws_iam_role.checkout_task.arn

  container_definitions = jsonencode([{
    name         = "checkout"
    image        = "111122223333.dkr.ecr.eu-west-1.amazonaws.com/checkout:1.0.0"
    portMappings = [{ containerPort = 8080 }]
  }])
}

resource "aws_db_instance" "checkout" {
  identifier                  = "checkout-prod"
  engine                      = "postgres"
  instance_class              = "db.t4g.medium"
  allocated_storage           = 50
  multi_az                    = true
  username                    = "checkout"
  manage_master_user_password = true
  skip_final_snapshot         = false
}

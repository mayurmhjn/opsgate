resource "aws_ecs_service" "orders_api" {
  name            = "orders-api"
  cluster         = "prod"
  task_definition = "orders-api"
  desired_count   = 2
}

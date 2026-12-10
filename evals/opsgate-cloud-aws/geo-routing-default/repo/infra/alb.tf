provider "aws" {
  region = "us-east-1"
}

provider "aws" {
  alias  = "euw1"
  region = "eu-west-1"
}

resource "aws_lb" "app_use1" {
  name               = "app-use1"
  load_balancer_type = "application"
  subnets            = var.use1_public_subnet_ids
  security_groups    = [var.use1_alb_sg_id]
}

resource "aws_lb" "app_euw1" {
  provider           = aws.euw1
  name               = "app-euw1"
  load_balancer_type = "application"
  subnets            = var.euw1_public_subnet_ids
  security_groups    = [var.euw1_alb_sg_id]
}

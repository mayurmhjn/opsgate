provider "aws" {
  region = var.region
}

variable "region" {
  type = string
}

resource "aws_cloudwatch_log_group" "orders_api" {
  name = "/aws/lambda/orders-api"

  tags = {
    service = "orders"
  }
}

resource "aws_cloudwatch_log_group" "payments_audit" {
  name = "/aws/lambda/payments-audit"

  tags = {
    service = "payments"
  }
}

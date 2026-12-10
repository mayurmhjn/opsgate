resource "aws_db_instance" "orders" {
  identifier                = "orders-prod"
  engine                    = "postgres"
  instance_class            = "db.t4g.medium"
  allocated_storage         = 50
  storage_encrypted         = true
  username                  = "orders_admin"
  password                  = var.db_password
  db_subnet_group_name      = var.db_subnet_group_name
  vpc_security_group_ids    = var.db_security_group_ids
  backup_retention_period   = 7
  deletion_protection       = true
  final_snapshot_identifier = "orders-prod-final"
}

variable "db_password" {
  type      = string
  sensitive = true
}

variable "db_subnet_group_name" {
  type = string
}

variable "db_security_group_ids" {
  type = list(string)
}

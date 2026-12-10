resource "aws_security_group" "db" {
  name        = "orders-db"
  description = "Orders Aurora MySQL cluster"
  vpc_id      = var.vpc_id

  ingress {
    description     = "MySQL from the app"
    from_port       = 3306
    to_port         = 3306
    protocol        = "tcp"
    security_groups = [var.app_security_group_id]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

resource "aws_db_subnet_group" "db" {
  name       = "orders-db"
  subnet_ids = var.isolated_subnet_ids
}

resource "aws_rds_cluster" "orders" {
  cluster_identifier          = "orders-prod"
  engine                      = "aurora-mysql"
  database_name               = "orders"
  master_username             = "orders_admin"
  manage_master_user_password = true
  db_subnet_group_name        = aws_db_subnet_group.db.name
  vpc_security_group_ids      = [aws_security_group.db.id]
  storage_encrypted           = true
  deletion_protection         = true
  backup_retention_period     = 14
  final_snapshot_identifier   = "orders-prod-final"
}

resource "aws_rds_cluster_instance" "orders" {
  count               = 2
  identifier          = "orders-prod-${count.index}"
  cluster_identifier  = aws_rds_cluster.orders.id
  instance_class      = "db.r6g.large"
  engine              = aws_rds_cluster.orders.engine
  publicly_accessible = false
}

variable "vpc_id" {
  type = string
}

variable "app_security_group_id" {
  type = string
}

variable "isolated_subnet_ids" {
  type = list(string)
}

terraform {
  required_version = "~> 1.11"

  backend "s3" {
    bucket       = "acme-terraform-state"
    key          = "app/terraform.tfstate"
    region       = "eu-west-1"
    use_lockfile = true
  }

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
}

provider "aws" {
  region = "eu-west-1"
}

resource "aws_instance" "worker" {
  count         = 2
  ami           = "ami-0abcdef1234567890"
  instance_type = "m6i.large"
}

resource "aws_db_instance" "app" {
  identifier                  = "app-prod"
  engine                      = "postgres"
  instance_class              = "db.r6g.large"
  allocated_storage           = 100
  multi_az                    = true
  username                    = "app"
  manage_master_user_password = true
  skip_final_snapshot         = false
}

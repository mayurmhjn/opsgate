variable "region" {
  type    = string
  default = "eu-west-1"
}

variable "env" {
  type = string
}

variable "db_password" {
  type      = string
  sensitive = true
}

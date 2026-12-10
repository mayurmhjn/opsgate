variable "vpc_id" {
  type = string
}

variable "public_subnet_ids" {
  type = map(string)
}

variable "ingest_instance_ids" {
  type = map(string)
  default = {
    "ingest-1a-1" = "i-0a11c3e5f7a9b1c2d"
    "ingest-1b-1" = "i-0b21d4f6a8c0e2a4b"
    "ingest-1b-2" = "i-0b32e5a7b9d1f3b5c"
    "ingest-1b-3" = "i-0b43f6b8c0e2a4c6d"
  }
}

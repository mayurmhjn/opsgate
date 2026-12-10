# Old reporting host, being retired.
resource "aws_instance" "reporting_old" {
  ami           = var.reporting_ami_id
  instance_type = "r6i.large"
  subnet_id     = var.private_subnet_ids["eu-west-1a"]
}

# Imported: vol-0abc
resource "aws_ebs_volume" "reporting_data" {
  availability_zone = "eu-west-1a"
  size              = 500
  type              = "gp3"
  encrypted         = true

  tags = {
    Name = "reporting-data"
  }
}

resource "aws_volume_attachment" "reporting_data_old" {
  device_name = "/dev/sdf"
  volume_id   = aws_ebs_volume.reporting_data.id
  instance_id = aws_instance.reporting_old.id
}

# New reporting host.
resource "aws_instance" "reporting" {
  ami           = var.reporting_ami_id
  instance_type = "r7i.large"
  subnet_id     = var.private_subnet_ids["eu-west-1b"]
}

resource "aws_launch_template" "api" {
  name_prefix   = "api-prod-"
  image_id      = var.api_ami_id
  instance_type = "c7g.large"

  vpc_security_group_ids = [var.api_sg_id]

  iam_instance_profile {
    name = var.api_instance_profile
  }
}

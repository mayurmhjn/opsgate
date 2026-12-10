data "aws_ami" "al2023" {
  most_recent = true
  owners      = ["amazon"]

  filter {
    name   = "name"
    values = ["al2023-ami-*-x86_64"]
  }
}

resource "aws_launch_template" "web" {
  name_prefix   = "web-prod-"
  image_id      = data.aws_ami.al2023.id
  instance_type = "m7i.large"

  vpc_security_group_ids = [var.web_sg_id]

  iam_instance_profile {
    name = var.web_instance_profile
  }

  user_data = base64encode(<<-EOT
    #!/bin/bash
    set -euxo pipefail
    dnf -y update
    dnf -y install git nginx gcc-c++ make python3-pip amazon-cloudwatch-agent
    curl -fsSL https://rpm.nodesource.com/setup_20.x | bash -
    dnf -y install nodejs
    git clone --depth 1 --branch "${var.release_tag}" https://github.com/example-org/web.git /opt/web
    cd /opt/web
    npm ci
    npm run build
    pip3 install -r tools/requirements.txt
    cp deploy/nginx.conf /etc/nginx/conf.d/web.conf
    cp deploy/web.service /etc/systemd/system/web.service
    systemctl daemon-reload
    systemctl enable --now nginx web amazon-cloudwatch-agent
  EOT
  )
}

resource "aws_autoscaling_group" "web" {
  name                      = "web-prod"
  min_size                  = 3
  max_size                  = 15
  vpc_zone_identifier       = var.private_subnet_ids
  target_group_arns         = [var.web_target_group_arn]
  health_check_type         = "ELB"
  health_check_grace_period = 600

  launch_template {
    id      = aws_launch_template.web.id
    version = "$Latest"
  }
}

resource "aws_instance" "k3s" {
  ami                    = var.ami_id
  instance_type          = var.instance_type
  subnet_id              = var.subnet_id
  vpc_security_group_ids = [var.security_group_id]
  iam_instance_profile   = "LabInstanceProfile"
  key_name               = var.key_name

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
  }

  user_data = <<-USERDATA
    #!/bin/bash
    apt-get update -y
    apt-get install -y docker.io curl
    systemctl start docker
    systemctl enable docker
    usermod -aG docker ubuntu
    curl -sfL https://get.k3s.io | sh -
    systemctl enable k3s
  USERDATA

  tags = {
    Name        = "${var.project_name}-k3s-server"
    Environment = var.environment
  }
}

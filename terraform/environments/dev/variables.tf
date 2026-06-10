variable "aws_region" {
  default = "us-east-1"
}

variable "project_name" {
  default = "clinica"
}

variable "environment" {
  default = "dev"
}

variable "key_name" {
  description = "Nombre del key pair en AWS Learner Lab"
  type        = string
}

variable "db_password" {
  description = "Password de la base de datos"
  type        = string
  sensitive   = true
}

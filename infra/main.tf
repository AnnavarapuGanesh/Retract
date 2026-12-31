terraform {
  required_version = "= 1.17.3"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "= 6.75.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

variable "alert_email" {
  type      = string
  sensitive = true
}

variable "admin_ipv4" {
  type = string
  validation {
    condition     = can(cidrnetmask("${var.admin_ipv4}/32"))
    error_message = "One admin IPv4 address is required."
  }
}

variable "existing_key_pair" {
  type = string
}

resource "aws_budgets_budget" "guard" {
  name         = "retract-account-monthly"
  budget_type  = "COST"
  time_unit    = "MONTHLY"
  limit_amount = "15"
  limit_unit   = "USD"
  dynamic "notification" {
    for_each = [50, 80, 100]
    content {
      comparison_operator        = "GREATER_THAN"
      notification_type          = "ACTUAL"
      threshold_type             = "PERCENTAGE"
      threshold                  = notification.value
      subscriber_email_addresses = [var.alert_email]
    }
  }
}

resource "aws_lightsail_instance" "demo" {
  depends_on        = [aws_budgets_budget.guard]
  name              = "retract-replay"
  availability_zone = "us-east-1a"
  blueprint_id      = "ubuntu_24_04"
  bundle_id         = "small_3_0"
  key_pair_name     = var.existing_key_pair
  ip_address_type   = "ipv4"
  tags              = { Project = "Retract" }
}

resource "aws_lightsail_instance_public_ports" "ingress" {
  instance_name = aws_lightsail_instance.demo.name
  port_info {
    protocol  = "tcp"
    from_port = 22
    to_port   = 22
    cidrs     = ["${var.admin_ipv4}/32"]
  }
  dynamic "port_info" {
    for_each = [80, 443]
    content {
      protocol  = "tcp"
      from_port = port_info.value
      to_port   = port_info.value
      cidrs     = ["0.0.0.0/0"]
    }
  }
}

resource "aws_lightsail_static_ip" "demo" {
  depends_on = [aws_lightsail_instance_public_ports.ingress]
  name       = "retract-ip"
}

resource "aws_lightsail_static_ip_attachment" "demo" {
  static_ip_name = aws_lightsail_static_ip.demo.name
  instance_name  = aws_lightsail_instance.demo.name
}

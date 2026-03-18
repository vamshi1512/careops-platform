terraform {
  required_version = ">= 1.6.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Configure an S3 backend and DynamoDB state locking for shared environments.
  # backend "s3" {}
}

provider "aws" {
  region = var.aws_region
}

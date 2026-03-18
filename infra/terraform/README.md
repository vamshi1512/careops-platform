# Terraform Foundation

This directory provisions a realistic AWS foundation for deploying `careops-platform` into an existing or future Kubernetes environment.

## What it creates

- VPC with DNS support
- Two public subnets
- Two private subnets
- Internet gateway
- Single NAT gateway
- Route tables and associations
- Security groups for app, PostgreSQL, and Redis tiers
- ECR repository for application images
- CloudWatch log group for workload logging

## Intended usage

This foundation is designed to pair with an EKS cluster, managed database, and managed Redis deployment. It deliberately stops short of provisioning a full cluster so the repository stays focused on an application platform baseline that is practical for portfolio demonstration and interview discussion.

## Commands

```bash
terraform -chdir=infra/terraform init
terraform -chdir=infra/terraform plan -var-file=terraform.tfvars.example
terraform -chdir=infra/terraform apply -var-file=terraform.tfvars.example
```

## Notes

- Replace `terraform.tfvars.example` with environment-specific values before apply.
- For team use, configure a remote backend with S3 and DynamoDB state locking.
- Connect your CD pipeline to the emitted ECR repository URL and deploy the app with Helm into the target cluster.

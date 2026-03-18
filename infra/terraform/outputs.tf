output "vpc_id" {
  description = "ID of the VPC created for the platform."
  value       = aws_vpc.this.id
}

output "public_subnet_ids" {
  description = "Public subnet IDs available for load balancers and NAT."
  value       = values(aws_subnet.public)[*].id
}

output "private_subnet_ids" {
  description = "Private subnet IDs for cluster nodes and workloads."
  value       = values(aws_subnet.private)[*].id
}

output "app_security_group_id" {
  description = "Security group ID for the CareOps application tier."
  value       = aws_security_group.app.id
}

output "database_security_group_id" {
  description = "Security group ID for PostgreSQL-compatible data stores."
  value       = aws_security_group.database.id
}

output "redis_security_group_id" {
  description = "Security group ID for Redis-compatible caches."
  value       = aws_security_group.redis.id
}

output "ecr_repository_url" {
  description = "ECR repository URL for container pushes from CI/CD."
  value       = aws_ecr_repository.app.repository_url
}

output "cloudwatch_log_group_name" {
  description = "CloudWatch log group that can receive application and platform logs."
  value       = aws_cloudwatch_log_group.app.name
}

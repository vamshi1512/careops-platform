# Observability Guide

## Logging

The API emits structured JSON logs with:

- log level
- timestamp
- logger name
- request ID
- HTTP method
- request path
- response status code
- request duration

This supports easy ingestion into centralized logging systems and makes request tracing practical during incident response.

## Metrics

The API exposes Prometheus metrics on `/metrics`.

Key custom metrics:

- `careops_http_requests_total`
- `careops_http_request_duration_seconds`
- `careops_dependency_ready`
- `process_start_time_seconds`

## Prometheus

[`monitoring/prometheus/prometheus.yml`](../monitoring/prometheus/prometheus.yml) scrapes:

- Prometheus itself
- the CareOps API

[`monitoring/prometheus/rules/alerts.yml`](../monitoring/prometheus/rules/alerts.yml) defines alerts for:

- service down
- elevated 5xx rate
- degraded dependency readiness

## Grafana

Grafana is provisioned automatically via:

- [`monitoring/grafana/provisioning/datasources/datasource.yml`](../monitoring/grafana/provisioning/datasources/datasource.yml)
- [`monitoring/grafana/provisioning/dashboards/dashboards.yml`](../monitoring/grafana/provisioning/dashboards/dashboards.yml)
- [`monitoring/grafana/dashboards/careops-platform.json`](../monitoring/grafana/dashboards/careops-platform.json)

The dashboard surfaces:

- overall request rate
- 5xx error rate
- dependency readiness
- health endpoint traffic
- request rate by status code
- process uptime

## Triage order

1. Check `/health/ready`.
2. Inspect recent logs for `request_failed`, `database_initialization_retry`, or `redis_initialization_failed`.
3. Confirm `careops_dependency_ready`.
4. Review 5xx trend and status-code distribution in Grafana.
5. Validate database and Redis reachability from the workload network.

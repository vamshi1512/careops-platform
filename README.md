# careops-platform

`careops-platform` is a production-style DevOps and platform engineering portfolio project that simulates a small healthcare operations platform. It is intentionally built to showcase end-to-end engineering across application delivery, containerization, orchestration, infrastructure, CI/CD, observability, and operational documentation.

## Why this project exists

This repository demonstrates the kind of work expected in DevOps, SRE, and platform engineering roles:

- building and shipping a Python API
- integrating PostgreSQL and Redis
- packaging workloads with Docker
- deploying to Kubernetes with raw manifests and Helm
- defining infrastructure foundations with Terraform
- wiring CI/CD with GitHub Actions
- exposing metrics, dashboards, and alerts
- writing operational runbooks and troubleshooting guides

## Architecture

```mermaid
flowchart LR
    Developer["Developer / Operator"] --> GitHub["GitHub Actions CI/CD"]
    GitHub --> Registry["Container Registry"]
    Registry --> K8s["Kubernetes Cluster"]
    Terraform["Terraform Foundation"] --> K8s
    User["Client / Consumer"] --> Ingress["Ingress / Service"]
    Ingress --> API["FastAPI CareOps API"]
    API --> Postgres["PostgreSQL"]
    API --> Redis["Redis Cache"]
    API --> Metrics["/metrics"]
    Metrics --> Prometheus["Prometheus"]
    Prometheus --> Grafana["Grafana"]
    Grafana --> Operator["Operational Dashboards"]
```

## What the stack includes

- Python 3.11
- FastAPI and Uvicorn
- SQLAlchemy with PostgreSQL
- Redis caching
- Docker and Docker Compose
- Kubernetes manifests
- Helm chart
- Terraform AWS foundation
- GitHub Actions CI/CD
- Prometheus and Grafana
- Pytest, Ruff, and Black
- Bash automation and Makefile helpers

## Repository layout

```text
careops-platform/
├── app/
├── docs/
├── helm/
├── infra/
├── k8s/
├── monitoring/
├── scripts/
├── tests/
├── .github/workflows/
├── docker-compose.yml
├── Dockerfile
├── Makefile
├── README.md
├── requirements.txt
└── pyproject.toml
```

## API surface

- `GET /health/live`
- `GET /health/ready`
- `GET /metrics`
- `GET /patients`
- `GET /patients/{id}`
- `POST /patients`
- `GET /appointments`
- `POST /appointments`

## Local development

Install dependencies directly:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The direct runtime expects PostgreSQL and Redis to be reachable via `DATABASE_URL` and `REDIS_URL`.

## Docker Compose workflow

The fastest local path is the full container stack:

```bash
cp .env.example .env
make up
bash scripts/deploy_local.sh
```

Services exposed locally:

- API: `http://localhost:8000`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000`

Default Grafana credentials:

- username: `admin`
- password: `careops-admin`

## Common Make targets

```bash
make install
make run
make test
make lint
make format
make seed
make up
make down
make logs
make k8s-apply
make helm-install
```

## Testing and linting

Run the local quality checks:

```bash
make lint
make test
```

The test suite uses SQLite and fake Redis to validate the API contract without needing external services.

## Kubernetes deployment

Raw manifests live in [`k8s/`](./k8s). They provide:

- namespace
- configmap
- secret template
- deployment
- service
- ingress
- horizontal pod autoscaler

Use the manifests when you want a simple, explicit deployment path or interview-friendly review of the core Kubernetes objects.

## Helm deployment

The chart in [`helm/careops-platform`](./helm/careops-platform) packages the same deployment contract behind configurable values for image tags, ingress, env vars, resources, and autoscaling.

Example:

```bash
helm upgrade --install careops-platform ./helm/careops-platform \
  --namespace careops \
  --create-namespace \
  --set image.repository=ghcr.io/<org>/careops-platform \
  --set image.tag=<tag> \
  --set secret.databaseUrl='postgresql+psycopg://...' \
  --set secret.redisUrl='redis://...'
```

## Terraform overview

[`infra/terraform`](./infra/terraform) provisions an AWS-ready platform foundation:

- VPC
- public and private subnets
- NAT and routing
- security groups
- ECR repository
- CloudWatch log group

It is designed to pair with an existing or future EKS cluster plus managed PostgreSQL and Redis services.

## CI/CD overview

Two GitHub Actions workflows are included:

- [`ci.yml`](./.github/workflows/ci.yml): installs dependencies, runs Ruff, runs Black, runs tests, and builds the Docker image
- [`cd.yml`](./.github/workflows/cd.yml): builds and pushes an image to GHCR, then provides a Helm-based deployment path using repository secrets

## Observability

Observability assets live under [`monitoring/`](./monitoring):

- Prometheus scrape config
- alert rules
- Grafana datasource provisioning
- a prebuilt dashboard

What is instrumented:

- structured JSON request logs with request IDs
- request counts and latency
- dependency readiness gauges
- health endpoint visibility
- process uptime

## Operational reliability decisions

- Environment-variable based configuration
- Readiness checks verify both database and Redis connectivity
- Structured JSON logging for ingestion into log platforms
- Request correlation via `X-Request-ID`
- Cache invalidation on write paths
- Retry-aware startup for database initialization
- Resource requests and limits in Kubernetes
- Horizontal autoscaling example
- Non-root container user in the application image

## Troubleshooting

See:

- [`docs/troubleshooting.md`](./docs/troubleshooting.md)
- [`docs/runbook.md`](./docs/runbook.md)
- [`docs/observability.md`](./docs/observability.md)
- [`docs/deployment.md`](./docs/deployment.md)

## Rollback notes

- Helm rollback via `helm rollback`
- Kubernetes rollback via previous image tag
- Compose rollback via previous Git revision and rebuild

## Assumptions and limitations

- The Kubernetes and Helm paths assume external PostgreSQL and Redis services.
- Database migrations are intentionally simplified to `create_all` for demo friendliness.
- Authentication and authorization are out of scope for this portfolio version.
- The Terraform layer focuses on reusable foundation instead of a full EKS cluster build.

## Future improvements

- Add Alembic migrations
- Add OpenTelemetry tracing
- Add authentication and RBAC
- Add canary rollout strategy
- Add ServiceMonitor and Alertmanager wiring
- Add load testing and synthetic checks

## Portfolio value

This project supports resume bullets around:

- Docker image engineering and multi-service local stacks
- Kubernetes operations and Helm packaging
- Terraform infrastructure baselining
- GitHub Actions CI/CD implementation
- Python service development and Bash automation
- logging, monitoring, alerting, and incident readiness
- troubleshooting discipline and operational documentation

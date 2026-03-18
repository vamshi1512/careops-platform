# Deployment Guide

## Local development

Run the full stack locally with Docker Compose:

```bash
cp .env.example .env
docker compose up -d --build
bash scripts/deploy_local.sh
```

The helper script waits for PostgreSQL and Redis, verifies API readiness, and seeds demo records.

## Raw Kubernetes manifests

The `k8s/` directory assumes PostgreSQL and Redis are provided externally, for example by Amazon RDS and ElastiCache or equivalent managed services.

1. Update [`k8s/secret.example.yaml`](../k8s/secret.example.yaml) with real `DATABASE_URL` and `REDIS_URL` values.
2. Build and push the application image.
3. Update the image reference in [`k8s/deployment.yaml`](../k8s/deployment.yaml).
4. Apply the manifests:

```bash
kubectl apply -f k8s/namespace.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/secret.example.yaml
kubectl apply -f k8s/deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml
kubectl apply -f k8s/hpa.yaml
```

## Helm deployment

The Helm chart is intended for repeatable environment promotion:

```bash
helm upgrade --install careops-platform ./helm/careops-platform \
  --namespace careops \
  --create-namespace \
  --set image.repository=ghcr.io/<org>/careops-platform \
  --set image.tag=<tag> \
  --set secret.databaseUrl='postgresql+psycopg://...' \
  --set secret.redisUrl='redis://...'
```

Recommended overrides:

- Set ingress hostnames per environment.
- Set `config.appEnv` to `staging` or `production`.
- Pin immutable image tags.
- Disable `AUTO_CREATE_TABLES` if schema changes are managed separately.

## Rollback

### Kubernetes manifests

Rollback by restoring the previous image tag in [`k8s/deployment.yaml`](../k8s/deployment.yaml) and reapplying the file.

### Helm

```bash
helm history careops-platform -n careops
helm rollback careops-platform <revision> -n careops
```

### Compose

```bash
docker compose down
git checkout <known-good-revision>
docker compose up -d --build
```

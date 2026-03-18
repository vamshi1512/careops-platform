# Troubleshooting Guide

## API does not start locally

Checks:

- Run `docker compose ps`.
- Run `docker compose logs app postgres redis`.
- Confirm the ports in `.env` are not already in use.

Likely causes:

- PostgreSQL or Redis did not become healthy.
- Incorrect `DATABASE_URL` or `REDIS_URL`.
- Container build failed because dependencies were not installed cleanly.

## `/health/ready` returns 503

Checks:

- Verify PostgreSQL connectivity with `docker compose exec postgres pg_isready -U careops -d careops`.
- Verify Redis with `docker compose exec redis redis-cli ping`.
- Inspect API logs for dependency failures.

Likely causes:

- database authentication mismatch
- Redis not reachable from the app network
- startup timing issue during fresh boot

## API returns 409 on patient creation

Cause:

- The patient email already exists. The API enforces unique emails to simulate real-world identity constraints.

Resolution:

- Use a unique email or query `GET /patients` before posting new records.

## Grafana shows no data

Checks:

- Open Prometheus at `http://localhost:9090/targets`.
- Confirm the `careops-app` target is `UP`.
- Confirm the API `/metrics` endpoint is reachable from the Prometheus container.

## Kubernetes pods stay unready

Checks:

- `kubectl get pods -n careops`
- `kubectl describe pod <pod> -n careops`
- `kubectl logs deploy/careops-platform -n careops`

Likely causes:

- Secret values are placeholders.
- Network policy or security group rules block database or Redis access.
- Image tag does not exist in the registry.

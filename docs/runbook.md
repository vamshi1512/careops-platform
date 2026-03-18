# Operational Runbook

## Objective

Maintain a stable API for patient and appointment operations while preserving visibility into dependency health and deployment status.

## Standard checks

1. Verify liveness: `curl http://<host>/health/live`
2. Verify readiness: `curl http://<host>/health/ready`
3. Check metrics: `curl http://<host>/metrics`
4. Review logs for request IDs tied to failures
5. Inspect Grafana and Prometheus alerts

## Incident: app down

1. Check deployment state or container state.
2. Validate the current image tag and most recent rollout.
3. Confirm the database and Redis endpoints are reachable.
4. Roll back if the incident started immediately after deployment.

## Incident: high 5xx rate

1. Inspect recent request logs with matching request IDs.
2. Identify whether failures cluster around one endpoint.
3. Check `careops_dependency_ready`.
4. Validate database latency, connection exhaustion, and Redis availability.
5. If the new release introduced the regression, roll back.

## Incident: readiness failures

1. Confirm secrets are correct.
2. Verify outbound connectivity from the workload to PostgreSQL and Redis.
3. Restart unhealthy pods only after root cause is identified.

## Safe rollback

- Helm: `helm rollback careops-platform <revision> -n careops`
- Kubernetes manifests: redeploy the last known-good image tag
- Compose: redeploy the previous Git revision and restart containers

## Recovery validation

- `/health/ready` returns `200`
- Prometheus target is `UP`
- Grafana 5xx rate returns to baseline
- Create and read patient records successfully

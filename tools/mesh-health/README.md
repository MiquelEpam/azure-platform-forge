# mesh-health

Tiny CLI that asks Prometheus a few PromQL questions and exits non-zero if the mesh isn't healthy. Designed to slot into a CI pipeline as a post-deploy gate, or be run interactively during an incident.

```bash
# Against an in-cluster Prometheus (port-forwarded):
kubectl -n monitoring port-forward svc/kps-kube-prometheus-stack-prometheus 9090:9090 &
mesh-health check \
  --prom http://localhost:9090 \
  --slo 0.995 \
  --namespace demo

# As a CI step after ArgoCD reports Synced:
mesh-health check --prom "$PROM_URL" --slo 0.995 --timeout 120
```

Exit codes:

| Code | Meaning |
| ---- | ------- |
| 0 | All checks pass |
| 1 | At least one SLO/alert check failed |
| 2 | Prometheus unreachable or query error |

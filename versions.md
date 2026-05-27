# Pinned tool and chart versions

All upgrades happen here; modules and workflows reference these numbers.

| Component | Version | Notes |
| --- | --- | --- |
| OpenTofu | `1.8.5` | Installed in CI via `opentofu/setup-opentofu@v1` |
| azurerm provider | `~> 4.14` | Declared in `infra/providers.tf` |
| Kubernetes (AKS) | `1.30` | `orchestrator_version` in `infra/modules/aks` |
| Helm | `3.16.x` | CI + local |
| ArgoCD chart (`argo/argo-cd`) | `7.7.10` | `clusters/dev/bootstrap/values.yaml` |
| Istio chart (`istio/*`) | `1.24.1` | `apps/istio/*/values.yaml` (base, istiod, gateway) |
| kube-prometheus-stack (`prometheus-community`) | `65.5.0` | `apps/monitoring/values.yaml` |
| Python | `3.12` | `services/demo-api`, `tools/mesh-health` |
| FastAPI | `>=0.115,<0.116` | `services/demo-api/pyproject.toml` |
| prometheus_client | `>=0.21,<0.22` | metrics exposition |
| opentelemetry-sdk | `>=1.29,<2.0` | traces (optional exporter) |
| typer | `>=0.15,<0.16` | `tools/mesh-health` CLI |

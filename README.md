# azure-platform-forge

End-to-end Azure platform engineering showcase: AKS provisioned with **OpenTofu**, GitOps with **ArgoCD**, service mesh with **Istio**, and observability via **Prometheus/Grafana** — driving a **Python FastAPI** workload and a small Python `mesh-health` CLI.

This repo is intentionally small but end-to-end: every listed technology is exercised with idiomatic patterns you'd ship in production.

## Architecture

```mermaid
flowchart LR
  dev[Developer] -->|git push| repo[GitHub repo]
  repo -->|CI lint/plan| gha[GitHub Actions]
  gha -->|tofu apply| azure[(Azure)]
  azure --> vnet[VNet and subnets]
  vnet --> aks[AKS cluster]
  repo -->|App of Apps sync| argocd[ArgoCD]
  argocd --> aks
  aks --> istio[Istio ingress and mTLS]
  istio --> demoApi[Python FastAPI demo-api]
  aks --> prom[Prometheus]
  prom --> graf[Grafana dashboards]
  demoApi -->|/metrics| prom
  cli[Python mesh-health CLI] -->|PromQL| prom
```

## Technology matrix

| Skill | Where it lives | What it demonstrates |
| --- | --- | --- |
| OpenTofu | [`infra/`](infra/) | Reusable modules (`network`, `aks`, `platform`), remote state, `tofu plan` gated in CI |
| Kubernetes | AKS cluster + namespaces | `istio-system`, `monitoring`, `argocd`, `demo` with NetworkPolicies |
| Helm | [`apps/istio`](apps/istio), [`apps/monitoring`](apps/monitoring), [`clusters/dev/bootstrap`](clusters/dev/bootstrap) | Pinned third-party charts (ArgoCD, Istio, kube-prometheus-stack) with values files |
| Kustomize | [`apps/demo-api`](apps/demo-api) | Base + `overlays/dev` for the first-party app (Helm-vs-Kustomize distinction) |
| ArgoCD | [`clusters/dev/root-app.yaml`](clusters/dev/root-app.yaml) | App-of-Apps bootstrap — one `kubectl apply` reconciles the cluster from git |
| Istio | [`apps/traffic`](apps/traffic) | `PeerAuthentication: STRICT` (zero-trust mTLS), Gateway + VirtualService, DestinationRule with retries/outlier detection, AuthorizationPolicy |
| Prometheus / Grafana | [`apps/monitoring`](apps/monitoring), [`observability/`](observability) | kube-prometheus-stack, custom dashboard, multi-window burn-rate alerts |
| Networking | [`infra/modules/network`](infra/modules/network) | VNet + dedicated AKS subnet (Azure CNI overlay), NSG, optional private-cluster flag, Azure DNS |
| Python | [`services/demo-api`](services/demo-api), [`tools/mesh-health`](tools/mesh-health) | FastAPI service instrumented with `prometheus_client` + OpenTelemetry, plus a Typer CLI that runs PromQL as a deploy gate |

## Quickstart

Prerequisites: `tofu >= 1.8`, `kubectl`, `helm >= 3.14`, `az` CLI logged in, a subscription you are happy to spend a few dollars on.

```bash
# 1. Provision infrastructure
cd infra
cp terraform.tfvars.example terraform.tfvars   # edit values
tofu init
tofu apply

# 2. Get kubeconfig
az aks get-credentials \
  --resource-group $(tofu output -raw resource_group_name) \
  --name           $(tofu output -raw aks_name)

# 3. Bootstrap ArgoCD + install the App-of-Apps
cd ../clusters/dev/bootstrap
./install.sh
kubectl apply -f ../root-app.yaml

# 4. Watch the platform come up
kubectl get applications -n argocd -w
```

Once all `Applications` are `Synced`/`Healthy`, the Istio ingress IP is printed by:

```bash
kubectl -n istio-system get svc istio-ingressgateway \
  -o jsonpath='{.status.loadBalancer.ingress[0].ip}'
```

## Running the Python bits locally

```bash
# FastAPI demo-api
cd services/demo-api
uv sync            # or: pip install -e '.[dev]'
uvicorn app.main:app --reload
curl localhost:8000/metrics

# mesh-health CLI
cd ../../tools/mesh-health
uv sync
mesh-health check --prom http://localhost:9090 --slo 0.995
```

## Cost and teardown

AKS (2 x `Standard_B2s` system + 1 x `Standard_B2s` spot) + a Standard SKU public IP for the Istio ingress is roughly **$60-90/month** if left running. Everything is declarative — destroy with:

```bash
cd infra && tofu destroy
```

The ArgoCD-managed objects go away with the cluster; the OpenTofu state bucket persists (delete manually if you're done for good).

## Repository layout

See the [plan](#) and [`docs/architecture.md`](docs/architecture.md) for the full tour. Short version:

```
infra/        OpenTofu (Azure)
clusters/     ArgoCD bootstrap + App-of-Apps root
apps/         GitOps payload (Helm values + Kustomize)
services/     First-party application source (FastAPI)
tools/        First-party automation (mesh-health CLI)
observability/ Grafana dashboards + Prometheus alert rules
docs/         Architecture and runbook
```

## Extensions (deliberately out of scope)

Called out here so reviewers see the awareness:

- **Multi-environment / multi-cluster** — fold in ArgoCD `ApplicationSet` with a cluster generator.
- **Progressive delivery** — add Argo Rollouts and wire Istio `VirtualService` weighted routing.
- **Policy** — Kyverno or OPA Gatekeeper for pod security and image-registry constraints.
- **Secrets** — External Secrets Operator with Azure Key Vault via Workload Identity (stubbed in `infra/modules/aks`).
- **SLO tooling** — Pyrra or Sloth to generate recording rules from SLO YAML instead of hand-written `PrometheusRule`s.

## License

MIT — see [`LICENSE`](LICENSE).

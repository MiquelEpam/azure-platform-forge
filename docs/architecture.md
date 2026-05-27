# Architecture

`azure-platform-forge` is a one-cluster lab where every moving piece is declarative. The bootstrap order is: **OpenTofu provisions Azure → ArgoCD is installed by a script → ArgoCD applies the App-of-Apps → ArgoCD reconciles every other component from git**.

## Layers

```mermaid
flowchart TB
  subgraph iac [Infrastructure as Code - infra/]
    tofu[OpenTofu root stack]
    modNet[module: network]
    modAks[module: aks]
    modPlat[module: platform]
  end

  subgraph azure [Azure]
    rg[Resource Group]
    vnet[VNet]
    subnet[subnet: snet-aks]
    nsg[NSG]
    aks[AKS cluster]
    acr[ACR]
    law[Log Analytics]
    dns[Azure DNS optional]
  end

  subgraph gitops [GitOps - clusters/dev]
    bootstrap[bootstrap install.sh]
    rootApp[root Application]
    children[child Applications]
  end

  subgraph platform [Platform workloads - apps/]
    istio[Istio base + istiod + gateway]
    monitoring[kube-prometheus-stack]
    traffic[Gateway + VirtualService + PeerAuth]
    demo[demo-api Kustomize]
  end

  subgraph code [First-party Python]
    svc[services/demo-api]
    cli[tools/mesh-health]
  end

  tofu --> modNet --> vnet
  tofu --> modAks --> aks
  tofu --> modPlat --> acr
  vnet --> subnet --> nsg
  aks --> acr
  aks --> law

  bootstrap --> aks
  bootstrap --> rootApp
  rootApp --> children
  children --> istio
  children --> monitoring
  children --> traffic
  children --> demo

  svc -->|image push| acr
  demo -->|pulls image| acr
  traffic --> demo
  istio --> traffic
  monitoring --> demo
  cli -.PromQL.-> monitoring
```

## Request path

```mermaid
sequenceDiagram
  participant U as User
  participant LB as Azure LB
  participant IG as Istio ingressgateway
  participant VS as VirtualService demo-api
  participant SC as Sidecar envoy (mTLS)
  participant APP as demo-api FastAPI
  participant P as Prometheus

  U->>LB: GET /api/hello
  LB->>IG: forward
  IG->>VS: route match /api -> rewrite /
  VS->>SC: mTLS upstream
  SC->>APP: HTTP 8000
  APP-->>SC: 200 + Prom metrics emit
  SC-->>IG: response
  IG-->>U: 200
  P->>APP: /metrics scrape (ServiceMonitor)
  P->>SC: Istio sidecar metrics scrape
```

## Network

| Network object | CIDR | Purpose |
| --- | --- | --- |
| VNet `forge-dev-vnet` | `10.40.0.0/16` | Single platform VNet |
| `snet-aks` | `10.40.1.0/24` | AKS nodes (Azure CNI overlay) |
| Pod CIDR (overlay) | `10.244.0.0/16` | Pod IPs; not routable outside the cluster |
| Service CIDR | `10.200.0.0/16` | Kubernetes services |
| NSG `forge-dev-aks-nsg` | — | Allows 80/443 from Internet; everything else default-deny |

## Namespaces

| Namespace | Managed by | Notes |
| --- | --- | --- |
| `argocd` | `clusters/dev/bootstrap` + self-managed `argocd` Application | GitOps controller |
| `istio-system` | `istio-base`, `istiod`, `istio-gateway` Applications | Control plane + ingress data plane |
| `monitoring` | `monitoring` Application (kube-prometheus-stack) | Prom, Grafana, Alertmanager |
| `demo` | `traffic` + `demo-api` Applications | `istio-injection=enabled`, `PeerAuthentication: STRICT` |

## Sync order

ArgoCD sync-waves make the bring-up deterministic:

| Wave | Component |
| --- | --- |
| 0 | `istio-base` (CRDs) |
| 1 | `istiod` |
| 2 | `istio-gateway`, `monitoring` |
| 3 | `traffic` (needs the CRDs from wave 0 + gateway from wave 2) |
| 4 | `demo-api`, `observability-rules` |

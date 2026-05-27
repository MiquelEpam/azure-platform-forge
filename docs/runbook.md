# Runbook

Operational recipes for day-2 work on `azure-platform-forge`.

## 0. Prerequisites

```bash
az login
az account set -s <subscription>
# Create the OpenTofu backend once (see comment in infra/providers.tf).
```

## 1. Bring up a fresh cluster

```bash
cd infra
cp terraform.tfvars.example terraform.tfvars   # edit project/location/dns_zone_name
tofu init && tofu apply

az aks get-credentials -g $(tofu output -raw resource_group_name) \
                        -n $(tofu output -raw aks_name)

cd ../clusters/dev/bootstrap && ./install.sh
kubectl apply -f ../root-app.yaml

kubectl get applications -n argocd -w
```

Expect ~5-10 minutes until all Applications are `Synced`/`Healthy`.

## 2. Get the public IP of the ingress

```bash
kubectl -n istio-system get svc istio-ingressgateway \
  -o jsonpath='{.status.loadBalancer.ingress[0].ip}'
```

Hit the demo:

```bash
IP=$(kubectl -n istio-system get svc istio-ingressgateway \
     -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
curl http://$IP/api/
curl http://$IP/api/hello?name=forge
curl -o /dev/null -w '%{http_code}\n' http://$IP/api/fail   # should 500
```

## 3. Access Grafana / Prometheus / ArgoCD UIs

```bash
kubectl -n monitoring port-forward svc/kps-grafana 3000:80
# login: admin / forge-dev-change-me

kubectl -n monitoring port-forward svc/kps-kube-prometheus-stack-prometheus 9090:9090

kubectl -n argocd port-forward svc/argocd-server 8080:443
# login: admin / (see bootstrap script output for initial password)
```

## 4. Promote a new demo-api image

```bash
ACR=$(tofu -chdir=infra output -raw acr_login_server)
az acr login -n ${ACR%%.*}

cd services/demo-api
docker build -t $ACR/demo-api:0.1.1 .
docker push $ACR/demo-api:0.1.1

# Bump the tag in apps/demo-api/overlays/dev/kustomization.yaml and commit.
# ArgoCD picks it up on its next reconcile loop.
```

## 5. Use `mesh-health` as a deploy gate

```bash
kubectl -n monitoring port-forward svc/kps-kube-prometheus-stack-prometheus 9090:9090 &
cd tools/mesh-health
uv sync
mesh-health check --prom http://localhost:9090 --slo 0.995 --timeout 120
echo "exit=$?"   # 0 healthy, 1 breach, 2 prom unreachable
```

## 6. Troubleshoot `PeerAuthentication: STRICT`

Symptom: a curl from another namespace to `demo-api.demo.svc.cluster.local` returns `connection reset`.

That's intentional — STRICT rejects non-mTLS traffic. Ways to test:

```bash
# In-mesh caller in the demo namespace (works):
kubectl -n demo run probe --rm -it --image=curlimages/curl --restart=Never -- \
  curl -sS http://demo-api/

# Caller without a sidecar (fails):
kubectl -n default run probe --rm -it --image=curlimages/curl --restart=Never -- \
  curl -sS http://demo-api.demo.svc.cluster.local/ ; echo $?
```

The authz policy in `apps/traffic/authorization-policy.yaml` also restricts callers to the ingress SA; in-namespace callers get `RBAC: access denied`.

## 7. Destroy everything

```bash
cd infra
tofu destroy
# The OpenTofu state container / storage account survive. Delete them by
# hand if you're done with the project:
#   az group delete -n tfstate-rg
```

#!/usr/bin/env bash
# Bootstrap ArgoCD into the already-provisioned AKS cluster.
# Idempotent: safe to re-run after upgrades or chart-value tweaks.
set -euo pipefail

CHART_VERSION="${CHART_VERSION:-7.7.10}"
NAMESPACE="${NAMESPACE:-argocd}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "==> Adding argo helm repo"
helm repo add argo https://argoproj.github.io/argo-helm >/dev/null
helm repo update argo >/dev/null

echo "==> Ensuring namespace ${NAMESPACE}"
kubectl get ns "${NAMESPACE}" >/dev/null 2>&1 || kubectl create ns "${NAMESPACE}"

echo "==> Installing / upgrading argo-cd ${CHART_VERSION}"
helm upgrade --install argocd argo/argo-cd \
  --namespace "${NAMESPACE}" \
  --version "${CHART_VERSION}" \
  --values "${SCRIPT_DIR}/values.yaml" \
  --wait --timeout 10m

echo "==> Initial admin password (delete the secret once you set a real password):"
kubectl -n "${NAMESPACE}" get secret argocd-initial-admin-secret \
  -o jsonpath='{.data.password}' | base64 -d && echo

cat <<EOF

ArgoCD is up. Apply the App-of-Apps root to take over the cluster:

  kubectl apply -f ${SCRIPT_DIR}/../root-app.yaml

Then port-forward the UI:

  kubectl -n ${NAMESPACE} port-forward svc/argocd-server 8080:443
EOF

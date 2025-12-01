# Architecture Report

## Overview

- **Namespaces:** 2
- **Deployments:** 3
- **Services:** 3
- **ServiceAccounts:** 4
- **Jobs:** 1
- **Connections:** 20

## Namespace Details

### Namespace: `cert-manager-system`

#### Deployments

| Name | Replicas | ServiceAccount | Containers |
|------|----------|----------------|------------|
| cert-manager-cainjector | 1 | cert-manager-cainjector | cert-manager-cainjector |
| cert-manager-webhook | 1 | cert-manager-webhook | cert-manager-webhook |
| cert-manager | 1 | cert-manager | cert-manager-controller |

#### Services

| Name | Type | Ports | Selector |
|------|------|-------|----------|
| cert-manager-cainjector | ClusterIP | 9402 | {'app.kubernetes.io/name': 'cainjector', 'app.kubernetes.io/instance': 'cert-manager', 'app.kubernetes.io/component': 'cainjector'} |
| cert-manager-webhook | ClusterIP | 443, 9402 | {'app.kubernetes.io/name': 'webhook', 'app.kubernetes.io/instance': 'cert-manager', 'app.kubernetes.io/component': 'webhook'} |
| cert-manager | ClusterIP | 9402 | {'app.kubernetes.io/name': 'cert-manager', 'app.kubernetes.io/instance': 'cert-manager', 'app.kubernetes.io/component': 'controller'} |

#### ServiceAccounts

- **cert-manager-cainjector**
  - RBAC Bindings:
    - ClusterRole/cert-manager-cainjector (via `cert-manager-cainjector`)
    - Role/cert-manager-cainjector:leaderelection (via `cert-manager-cainjector:leaderelection`)
- **cert-manager-startupapicheck**
  - RBAC Bindings:
    - Role/cert-manager-startupapicheck:create-cert (via `cert-manager-startupapicheck:create-cert`)
- **cert-manager-webhook**
  - RBAC Bindings:
    - ClusterRole/cert-manager-webhook:subjectaccessreviews (via `cert-manager-webhook:subjectaccessreviews`)
    - Role/cert-manager-webhook:dynamic-serving (via `cert-manager-webhook:dynamic-serving`)
- **cert-manager**
  - RBAC Bindings:
    - ClusterRole/cert-manager-controller-approve:cert-manager-io (via `cert-manager-controller-approve:cert-manager-io`)
    - ClusterRole/cert-manager-controller-certificates (via `cert-manager-controller-certificates`)
    - ClusterRole/cert-manager-controller-certificatesigningrequests (via `cert-manager-controller-certificatesigningrequests`)
    - ClusterRole/cert-manager-controller-challenges (via `cert-manager-controller-challenges`)
    - ClusterRole/cert-manager-controller-clusterissuers (via `cert-manager-controller-clusterissuers`)
    - ClusterRole/cert-manager-controller-ingress-shim (via `cert-manager-controller-ingress-shim`)
    - ClusterRole/cert-manager-controller-issuers (via `cert-manager-controller-issuers`)
    - ClusterRole/cert-manager-controller-orders (via `cert-manager-controller-orders`)
    - Role/cert-manager-tokenrequest (via `cert-manager-tokenrequest`)
    - Role/cert-manager:leaderelection (via `cert-manager:leaderelection`)

### Namespace: `kube-system`


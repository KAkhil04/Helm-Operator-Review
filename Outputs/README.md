# 📂 Outputs Directory

This directory contains all vendor product security review scan results.

## Directory Structure

```
Outputs/
└── {VENDOR_NAME}/
    └── {PRODUCT_NAME}/
        └── {TIMESTAMP}/
            ├── original/              # Original vendor files (Helm charts, manifests)
            ├── extracted/             # Extracted/templated manifests
            ├── organized/             # Manifests organized by Kubernetes kind
            │   ├── crds/                      # CustomResourceDefinitions
            │   ├── deployments/               # Deployments
            │   ├── statefulsets/              # StatefulSets
            │   ├── daemonsets/                # DaemonSets
            │   ├── services/                  # Services
            │   ├── configmaps/                # ConfigMaps
            │   ├── secrets/                   # Secrets
            │   ├── serviceaccounts/           # ServiceAccounts
            │   ├── roles/                     # Roles
            │   ├── rolebindings/              # RoleBindings
            │   ├── clusterroles/              # ClusterRoles
            │   ├── clusterrolebindings/       # ClusterRoleBindings
            │   ├── networkpolicies/           # NetworkPolicies
            │   ├── ingresses/                 # Ingresses
            │   ├── pvcs/                      # PersistentVolumeClaims
            │   ├── jobs/                      # Jobs
            │   ├── cronjobs/                  # CronJobs
            │   ├── securitycontextconstraints/ # SCCs (OpenShift)
            │   ├── webhooks/                  # Webhook Configurations
            │   └── others/                    # Other resource types
            └── reports/               # Security analysis reports
                ├── SUMMARY-REPORT.txt
                ├── external-images-report.txt
                ├── privileged-containers-report.txt
                ├── rbac-permissions-report.txt
                ├── scc-analysis-report.txt
                └── helm-template.log
```

## Example

After running a review on cert-manager:

```
Outputs/
└── Jetstack/
    └── cert-manager/
        └── 20251130_203829/
            ├── original/
            │   └── cert-manager/          # Original Helm chart
            ├── extracted/
            │   └── cert-manager/
            │       └── templates/         # Templated YAML files
            ├── organized/
            │   ├── deployments/
            │   │   ├── cert-manager-deployment.yaml
            │   │   ├── cert-manager-webhook-deployment.yaml
            │   │   └── cert-manager-cainjector-deployment.yaml
            │   ├── services/
            │   │   ├── cert-manager-service.yaml
            │   │   ├── cert-manager-webhook-service.yaml
            │   │   └── cert-manager-cainjector-service.yaml
            │   ├── clusterroles/
            │   │   ├── cert-manager-controller-issuers-clusterrole.yaml
            │   │   ├── cert-manager-controller-certificates-clusterrole.yaml
            │   │   └── ...
            │   ├── roles/
            │   │   ├── cert-manager-leaderelection-role.yaml
            │   │   └── ...
            │   └── webhooks/
            │       ├── cert-manager-webhook-validatingwebhookconfiguration.yaml
            │       └── cert-manager-webhook-mutatingwebhookconfiguration.yaml
            └── reports/
                ├── SUMMARY-REPORT.txt
                ├── external-images-report.txt
                ├── privileged-containers-report.txt
                ├── rbac-permissions-report.txt
                └── scc-analysis-report.txt
```

## Usage

### View Latest Review

```bash
cd Outputs/{VENDOR}/{PRODUCT}
ls -lt | head -5
```

### View Summary Report

```bash
cat Outputs/{VENDOR}/{PRODUCT}/{TIMESTAMP}/reports/SUMMARY-REPORT.txt
```

### Browse Organized Manifests

```bash
# View all Roles
ls -la Outputs/{VENDOR}/{PRODUCT}/{TIMESTAMP}/organized/roles/

# View all ClusterRoles
ls -la Outputs/{VENDOR}/{PRODUCT}/{TIMESTAMP}/organized/clusterroles/

# View all Deployments
ls -la Outputs/{VENDOR}/{PRODUCT}/{TIMESTAMP}/organized/deployments/
```

### Find Specific Resource Type

```bash
# Find all external images
cat Outputs/{VENDOR}/{PRODUCT}/{TIMESTAMP}/reports/external-images-report.txt

# Find all RBAC issues
cat Outputs/{VENDOR}/{PRODUCT}/{TIMESTAMP}/reports/rbac-permissions-report.txt
```

## Benefits

✅ **Organized by Kind** - Each Kubernetes resource type in its own folder  
✅ **Easy Navigation** - Find Roles in roles/, ClusterRoles in clusterroles/, etc.  
✅ **Timestamped** - Multiple reviews preserved with timestamps  
✅ **Vendor Segregation** - Each vendor's products in separate directories  
✅ **Comprehensive Reports** - All security findings documented  

## Cleanup

To remove old reviews:

```bash
# Remove reviews older than 30 days
find Outputs/ -type d -name "202*" -mtime +30 -exec rm -rf {} \;

# Remove specific vendor
rm -rf Outputs/{VENDOR_NAME}

# Remove specific product
rm -rf Outputs/{VENDOR_NAME}/{PRODUCT_NAME}
```

---

**Note:** This directory is automatically created by the vendor-product-review.sh script.

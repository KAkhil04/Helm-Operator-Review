# Wave-5: Deployment Diagram Guide

## Overview

Wave-5 adds **visual deployment diagrams** showing resource relationships, namespace organization, and connections between components.

---

## 📊 Generated Diagrams

### 1. **DEPLOYMENT-DIAGRAM.md** (Mermaid Format)

**Purpose:** Interactive diagrams for documentation and visualization tools

**Features:**
- ✅ **Namespace-based organization** with visual grouping
- ✅ **Two diagrams:**
  - Main deployment diagram (resources by namespace)
  - RBAC connections diagram (ServiceAccount → Role bindings)
- ✅ **Visual elements:**
  - 📦 Deployments
  - 🌐 Services
  - 👤 ServiceAccounts
  - ⚙️ Jobs
  - 🔗 Webhooks
  - 🏢 Namespace boundaries
  - 🌍 Cluster-wide resources

**Usage:**
- View in GitHub (automatic rendering)
- Use with Mermaid Live Editor (https://mermaid.live)
- Embed in documentation
- Export as PNG/SVG

**Example:**
```mermaid
graph TB
    subgraph cert-manager-system["🏢 Namespace: cert-manager-system"]
        deploy["📦 Deployment<br/>cert-manager<br/>Replicas: 1"]
        svc["🌐 Service<br/>cert-manager<br/>Type: ClusterIP"]
        sa["👤 ServiceAccount<br/>cert-manager"]
    end
    
    deploy -->|uses| sa
```

---

### 2. **DEPLOYMENT-DIAGRAM.txt** (ASCII Art)

**Purpose:** Text-based diagram for terminals and text editors

**Features:**
- ✅ **Hierarchical structure** with tree-style formatting
- ✅ **Namespace sections** clearly separated
- ✅ **Resource details:**
  - Deployment replicas, containers, ServiceAccounts
  - Service types, ports, selectors
  - ServiceAccount RBAC bindings
  - Job configurations
- ✅ **Connection summary** at the end

**Usage:**
- View in any text editor
- Include in terminal output
- Print for offline review
- Email-friendly format

**Example:**
```
================================================================================
NAMESPACE: cert-manager-system
================================================================================

DEPLOYMENTS:
--------------------------------------------------------------------------------
  📦 cert-manager-cainjector
     ├─ Replicas: 1
     ├─ ServiceAccount: cert-manager-cainjector
     └─ Containers: cert-manager-cainjector

SERVICE ACCOUNTS:
--------------------------------------------------------------------------------
  👤 cert-manager-cainjector
     └─ RBAC Bindings:
        ├─ ClusterRole/cert-manager-cainjector (via cert-manager-cainjector)
        ├─ Role/cert-manager-cainjector:leaderelection (via cert-manager-cainjector:leaderelection)
```

---

### 3. **ARCHITECTURE-REPORT.md** (Detailed Report)

**Purpose:** Comprehensive architecture documentation

**Features:**
- ✅ **Overview statistics**
  - Total namespaces
  - Total deployments, services, ServiceAccounts
  - Total connections
- ✅ **Namespace details** with tables
  - Deployments table (name, replicas, SA, containers)
  - Services table (name, type, ports, selector)
  - ServiceAccounts with RBAC bindings
- ✅ **Markdown format** for documentation

**Usage:**
- Include in architecture documentation
- Share with stakeholders
- Reference during reviews
- Track changes over time

---

## 🔍 Understanding the Diagrams

### Namespace Organization

**cert-manager-system** (Primary namespace)
- 3 Deployments (cainjector, webhook, controller)
- 3 Services (one per deployment)
- 4 ServiceAccounts
- 1 Job (startupapicheck)

**kube-system** (Leaderelection)
- Roles and RoleBindings for leader election

**cluster-wide** (Global resources)
- ClusterRoles (13 roles)
- ClusterRoleBindings (10 bindings)
- Webhooks (2 configurations)

---

## 🔗 Connection Types

### 1. **Deployment → ServiceAccount** (uses)
```
Deployment/cert-manager --uses--> ServiceAccount/cert-manager
```
**Meaning:** Deployment runs with this ServiceAccount's permissions

### 2. **ServiceAccount → ClusterRole** (bound-to)
```
ServiceAccount/cert-manager --bound-to--> ClusterRole/cert-manager-controller-certificates
```
**Meaning:** ServiceAccount has permissions defined in ClusterRole

### 3. **Webhook → Service** (calls)
```
ValidatingWebhookConfiguration/cert-manager-webhook --calls--> Service/cert-manager-webhook
```
**Meaning:** Webhook sends admission requests to this Service

### 4. **Job → ServiceAccount** (uses)
```
Job/cert-manager-startupapicheck --uses--> ServiceAccount/cert-manager-startupapicheck
```
**Meaning:** Job runs with this ServiceAccount's permissions

---

## 📋 cert-manager Architecture

### Component Breakdown

#### 1. **cert-manager-cainjector**
- **Type:** Deployment (1 replica)
- **Purpose:** Injects CA certificates into webhooks and APIServices
- **ServiceAccount:** cert-manager-cainjector
- **RBAC:** 
  - ClusterRole: cert-manager-cainjector (secrets, webhooks, apiservices)
  - Role: cert-manager-cainjector:leaderelection (kube-system)
- **Service:** ClusterIP on port 9402 (metrics)

#### 2. **cert-manager** (Controller)
- **Type:** Deployment (1 replica)
- **Purpose:** Main controller managing certificates
- **ServiceAccount:** cert-manager
- **RBAC:** 8 ClusterRoles + 2 Roles
  - cert-manager-controller-issuers
  - cert-manager-controller-clusterissuers
  - cert-manager-controller-certificates
  - cert-manager-controller-orders
  - cert-manager-controller-challenges
  - cert-manager-controller-ingress-shim
  - cert-manager-controller-approve:cert-manager-io
  - cert-manager-controller-certificatesigningrequests
  - cert-manager:leaderelection (kube-system)
  - cert-manager-tokenrequest (cert-manager-system)
- **Service:** ClusterIP on port 9402 (metrics)

#### 3. **cert-manager-webhook**
- **Type:** Deployment (1 replica)
- **Purpose:** Admission webhook for validation/mutation
- **ServiceAccount:** cert-manager-webhook
- **RBAC:**
  - ClusterRole: cert-manager-webhook:subjectaccessreviews
  - Role: cert-manager-webhook:dynamic-serving (cert-manager-system)
- **Service:** ClusterIP on ports 443 (webhook), 9402 (metrics)
- **Webhooks:** 
  - ValidatingWebhookConfiguration
  - MutatingWebhookConfiguration

#### 4. **cert-manager-startupapicheck**
- **Type:** Job (one-time)
- **Purpose:** Verify API availability at startup
- **ServiceAccount:** cert-manager-startupapicheck
- **RBAC:**
  - Role: cert-manager-startupapicheck:create-cert (cert-manager-system)

---

## 🎯 Use Cases

### 1. **Security Review**

**Question:** What permissions does cert-manager-cainjector have?

**Steps:**
1. Open `DEPLOYMENT-DIAGRAM.txt`
2. Find "cert-manager-cainjector" in SERVICE ACCOUNTS section
3. Review RBAC Bindings:
   - ClusterRole/cert-manager-cainjector → Check RBAC-ANALYSIS.xlsx
   - Role/cert-manager-cainjector:leaderelection → Check RBAC-ANALYSIS.xlsx

**Result:** Complete permission mapping

---

### 2. **Troubleshooting**

**Question:** Why is the webhook not working?

**Steps:**
1. Open `DEPLOYMENT-DIAGRAM.md` in Mermaid viewer
2. Trace webhook flow:
   - ValidatingWebhookConfiguration → Service/cert-manager-webhook
   - Service → Deployment/cert-manager-webhook
   - Deployment → ServiceAccount/cert-manager-webhook
3. Check each component:
   - Is Deployment running?
   - Is Service accessible?
   - Does ServiceAccount have correct RBAC?

**Result:** Identify the failing component

---

### 3. **Architecture Documentation**

**Question:** How does cert-manager work?

**Steps:**
1. Open `ARCHITECTURE-REPORT.md`
2. Review Overview section for statistics
3. Review each namespace section for details
4. Include Mermaid diagrams in documentation

**Result:** Complete architecture documentation

---

### 4. **Compliance Audit**

**Question:** Show me all components and their connections

**Steps:**
1. Present `DEPLOYMENT-DIAGRAM.md` (visual)
2. Provide `DEPLOYMENT-DIAGRAM.txt` (detailed)
3. Reference `ARCHITECTURE-REPORT.md` (comprehensive)
4. Cross-reference with `RBAC-ANALYSIS.xlsx` (permissions)

**Result:** Complete audit trail

---

## 📊 Statistics

### cert-manager Deployment

| Metric | Count |
|--------|-------|
| **Namespaces** | 2 (cert-manager-system, kube-system) |
| **Deployments** | 3 |
| **Services** | 3 |
| **ServiceAccounts** | 4 |
| **Jobs** | 1 |
| **ClusterRoles** | 13 |
| **ClusterRoleBindings** | 10 |
| **Roles** | 5 |
| **RoleBindings** | 5 |
| **Webhooks** | 2 |
| **Connections** | 23 |

---

## 🔧 Viewing Mermaid Diagrams

### Option 1: GitHub
1. Push `DEPLOYMENT-DIAGRAM.md` to GitHub
2. View in browser (automatic rendering)

### Option 2: Mermaid Live Editor
1. Open https://mermaid.live
2. Copy content from `DEPLOYMENT-DIAGRAM.md`
3. Paste into editor
4. Export as PNG/SVG

### Option 3: VS Code Extension
1. Install "Markdown Preview Mermaid Support" extension
2. Open `DEPLOYMENT-DIAGRAM.md`
3. Click "Preview" button

### Option 4: Command Line
```bash
# Install mermaid-cli
npm install -g @mermaid-js/mermaid-cli

# Generate PNG
mmdc -i DEPLOYMENT-DIAGRAM.md -o deployment-diagram.png

# Generate SVG
mmdc -i DEPLOYMENT-DIAGRAM.md -o deployment-diagram.svg
```

---

## 🎨 Diagram Customization

### Modify Colors

Edit `diagram_generator.py`:

```python
# Change namespace colors
f.write(f"    subgraph {namespace}[\"🏢 Namespace: {namespace}\"]\n")
f.write(f"    style {namespace} fill:#e1f5ff,stroke:#01579b\n")

# Change resource colors
f.write(f"    style {deploy_id} fill:#c8e6c9,stroke:#2e7d32\n")  # Green for deployments
f.write(f"    style {svc_id} fill:#fff9c4,stroke:#f57f17\n")     # Yellow for services
```

### Add More Resources

Edit `diagram_generator.py` to collect additional resource types:
- ConfigMaps
- Secrets
- PersistentVolumeClaims
- Ingresses
- NetworkPolicies

---

## 📝 Best Practices

### 1. **Version Control**
- Commit diagrams with code changes
- Track architecture evolution
- Compare versions for changes

### 2. **Documentation**
- Include diagrams in README
- Reference in architecture docs
- Update with each release

### 3. **Reviews**
- Use diagrams in security reviews
- Share with stakeholders
- Present in architecture meetings

### 4. **Troubleshooting**
- Reference during incidents
- Trace component connections
- Identify dependencies

---

## 🚀 Wave-5 Benefits

1. **Visual Understanding** - See architecture at a glance
2. **Connection Mapping** - Understand component relationships
3. **Namespace Organization** - Clear resource grouping
4. **RBAC Visualization** - See permission flows
5. **Documentation Ready** - Multiple formats for different audiences
6. **Troubleshooting Aid** - Trace issues through components
7. **Compliance Support** - Show architecture to auditors

---

## 📦 Complete Wave-5 Output

```
reports/
├── RBAC-ANALYSIS.xlsx           # Excel with RBAC details
├── DEPLOYMENT-DIAGRAM.md        # Mermaid diagrams (interactive)
├── DEPLOYMENT-DIAGRAM.txt       # ASCII art (text-based)
└── ARCHITECTURE-REPORT.md       # Detailed documentation
```

**Total:** 4 files, all essential, no clutter!

---

## ✅ All Waves Complete

- ✅ **Wave-1:** Render and organize manifests
- ✅ **Wave-2:** Namespace-based organization
- ✅ **Wave-3:** Banking security analysis
- ✅ **Wave-4:** Cleanup and optimization
- ✅ **Wave-5:** Deployment diagrams and architecture visualization

**Result:** Production-ready, comprehensive, visual security review workflow! 🎉

---

**Generated by:** vendor-product-review.sh (Wave-5)  
**Analysis Type:** RBAC + Architecture Diagrams  
**Output:** Clean, visual, production-ready

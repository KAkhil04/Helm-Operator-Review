# Vendor Product Security Review - Wave 1-5

Automated security review workflow for Kubernetes/OpenShift Helm charts and Operators, focused on RBAC analysis and deployment architecture visualization.

---

## 🚀 Quick Start

```bash
# Review a Helm chart
./vendor-product-review.sh -v Jetstack -p cert-manager -t helm -s cert-manager

# Output: 4 essential files in reports/
# - RBAC-ANALYSIS.xlsx (Excel with RBAC details)
# - DEPLOYMENT-DIAGRAM.md (Mermaid diagrams)
# - DEPLOYMENT-DIAGRAM.txt (ASCII art)
# - ARCHITECTURE-REPORT.md (Detailed documentation)
```

---

## 📁 Project Structure

```
SRE/
├── vendor-product-review.sh    # Main orchestration script
├── rbac_analyzer.py            # RBAC analysis (Excel output)
├── diagram_generator.py        # Deployment diagrams (Mermaid + ASCII)
├── organize_manifests.py       # Manifest organization by type/namespace
├── install-tools.ps1           # Windows tool installation
├── WAVE4-CLEANUP-SUMMARY.md    # Wave-4 documentation
├── WAVE5-DIAGRAM-GUIDE.md      # Wave-5 documentation
├── README.md                   # This file
├── cert-manager/               # Example Helm chart for testing
└── Outputs/                    # Review outputs (timestamped)
    └── [Vendor]/[Product]/[Timestamp]/
        ├── original/           # Original Helm chart/manifests
        ├── organized/          # Organized by type and namespace
        └── reports/            # Generated reports (4 files)
```

---

## 🎯 Features

### Wave 1-5 Evolution

| Wave | Feature | Output |
|------|---------|--------|
| **Wave-1** | Render & organize manifests | Manifests by resource type |
| **Wave-2** | Namespace isolation | Manifests by namespace |
| **Wave-3** | Banking security analysis | Comprehensive security reports |
| **Wave-4** | Cleanup & optimization | Removed unnecessary files |
| **Wave-5** | Deployment diagrams | **Visual architecture diagrams** |

### Current Features (Wave-5)

✅ **RBAC Analysis**
- Excel file with 2 sheets (ClusterScoped, NamespaceScoped)
- ClusterRoles, ClusterRoleBindings, Roles, RoleBindings
- Color-coded, formatted, ready for review

✅ **Deployment Diagrams**
- Mermaid format (GitHub-ready, interactive)
- ASCII art (terminal-friendly)
- Shows namespaces, resources, connections

✅ **Architecture Documentation**
- Detailed Markdown report
- Resource tables by namespace
- Connection summaries

✅ **Clean Output**
- Only 4 essential files
- No temporary files
- Fast execution (15 seconds)

---

## 📋 Prerequisites

### Required Tools

```bash
# Check prerequisites
helm version      # Helm 3.x
python3 --version # Python 3.7+
yq --version      # yq 4.x
```

### Install on Windows

```powershell
# Run PowerShell as Administrator
.\install-tools.ps1
```

### Install on Linux/Mac

```bash
# Helm
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# yq
sudo wget -qO /usr/local/bin/yq https://github.com/mikefarah/yq/releases/latest/download/yq_linux_amd64
sudo chmod +x /usr/local/bin/yq

# Python packages
pip install pyyaml openpyxl
```

---

## 🔧 Usage

### Basic Usage

```bash
./vendor-product-review.sh -v VENDOR -p PRODUCT -t TYPE -s SOURCE_PATH
```

**Parameters:**
- `-v VENDOR` - Vendor name (e.g., Jetstack, RedHat, HashiCorp)
- `-p PRODUCT` - Product name (e.g., cert-manager, vault, consul)
- `-t TYPE` - Source type: `helm` or `operator`
- `-s SOURCE` - Path to Helm chart directory or operator manifests

### Examples

**1. Review Helm Chart**
```bash
./vendor-product-review.sh -v Jetstack -p cert-manager -t helm -s ./cert-manager
```

**2. Review Operator**
```bash
./vendor-product-review.sh -v RedHat -p vault-operator -t operator -s ./vault-operator-manifests
```

**3. Review from Helm Repository**
```bash
# Add repo and pull chart
helm repo add jetstack https://charts.jetstack.io
helm pull jetstack/cert-manager --untar

# Review
./vendor-product-review.sh -v Jetstack -p cert-manager -t helm -s ./cert-manager
```

---

## 📊 Output Files

### 1. RBAC-ANALYSIS.xlsx

**Excel file with 2 sheets:**

**Sheet 1: ClusterScoped**
- ClusterRoles (permissions by API group, resource, verbs)
- ClusterRoleBindings (ServiceAccount → ClusterRole mappings)

**Sheet 2: NamespaceScoped**
- Roles (namespace-specific permissions)
- RoleBindings (ServiceAccount → Role mappings)

**Features:**
- Color-coded headers (Blue for cluster, Green for namespace)
- RED highlighting for wildcard (`*`) permissions
- Auto-sized columns
- Professional formatting

---

### 2. DEPLOYMENT-DIAGRAM.md

**Mermaid diagrams (2 diagrams):**

**Diagram 1: Deployment Architecture**
```mermaid
graph TB
    subgraph namespace["🏢 Namespace"]
        deploy["📦 Deployment"]
        svc["🌐 Service"]
        sa["👤 ServiceAccount"]
    end
    deploy -->|uses| sa
```

**Diagram 2: RBAC Connections**
```mermaid
graph LR
    sa["👤 ServiceAccount"] -->|bound-to| role["🔐 ClusterRole"]
```

**View in:**
- GitHub (automatic rendering)
- Mermaid Live Editor (https://mermaid.live)
- VS Code (with Mermaid extension)

---

### 3. DEPLOYMENT-DIAGRAM.txt

**ASCII art diagram:**

```
================================================================================
NAMESPACE: cert-manager-system
================================================================================

DEPLOYMENTS:
  📦 cert-manager
     ├─ Replicas: 1
     ├─ ServiceAccount: cert-manager
     └─ Containers: cert-manager-controller

SERVICE ACCOUNTS:
  👤 cert-manager
     └─ RBAC Bindings:
        ├─ ClusterRole/cert-manager-controller-certificates
        └─ Role/cert-manager:leaderelection
```

**Use for:**
- Terminal viewing
- Text editor review
- Email-friendly format
- Offline review

---

### 4. ARCHITECTURE-REPORT.md

**Detailed Markdown report:**

- Overview statistics
- Namespace details with tables
- Resource breakdown (Deployments, Services, ServiceAccounts)
- RBAC binding details

**Use for:**
- Architecture documentation
- Stakeholder communication
- Compliance reporting

---

## 🔍 Review Workflow

### Step 1: Run Analysis

```bash
./vendor-product-review.sh -v Jetstack -p cert-manager -t helm -s cert-manager
```

**Output:**
```
[SUCCESS] Review complete! Check reports in: Outputs/Jetstack/cert-manager/20251130_223700/reports
[INFO] Generated Reports:
[INFO]   - RBAC-ANALYSIS.xlsx (Excel with ClusterScoped & NamespaceScoped sheets)
[INFO]   - DEPLOYMENT-DIAGRAM.md (Mermaid diagrams)
[INFO]   - DEPLOYMENT-DIAGRAM.txt (ASCII art)
[INFO]   - ARCHITECTURE-REPORT.md (Detailed architecture)
```

---

### Step 2: Review RBAC Permissions

1. **Open** `RBAC-ANALYSIS.xlsx`
2. **Check ClusterScoped sheet:**
   - Look for RED-highlighted wildcards
   - Review secret access permissions
   - Verify webhook modification permissions
3. **Check NamespaceScoped sheet:**
   - Review namespace-specific roles
   - Check for cross-namespace access
4. **Document findings**

---

### Step 3: Review Architecture

1. **Open** `DEPLOYMENT-DIAGRAM.md` in GitHub or Mermaid viewer
2. **Trace connections:**
   - Deployment → ServiceAccount → ClusterRole
   - Webhook → Service → Deployment
3. **Verify namespace isolation**
4. **Check for unexpected connections**

---

### Step 4: Generate Report

1. **Use** `ARCHITECTURE-REPORT.md` for documentation
2. **Include** Mermaid diagrams in presentation
3. **Reference** RBAC Excel for detailed permissions
4. **Provide** ASCII diagram for quick reference

---

## 🎯 Use Cases

### 1. Security Review

**Goal:** Assess security posture before deployment

**Steps:**
1. Run analysis
2. Review RBAC-ANALYSIS.xlsx for dangerous permissions
3. Check for wildcards, secret access, privileged operations
4. Document findings and remediation

**Time:** 30 minutes

---

### 2. Architecture Documentation

**Goal:** Document deployment architecture

**Steps:**
1. Run analysis
2. Include Mermaid diagrams in architecture docs
3. Use ARCHITECTURE-REPORT.md as base documentation
4. Update with deployment-specific details

**Time:** 1 hour

---

### 3. Compliance Audit

**Goal:** Demonstrate security controls to auditors

**Steps:**
1. Run analysis
2. Present DEPLOYMENT-DIAGRAM.md (visual)
3. Provide RBAC-ANALYSIS.xlsx (detailed permissions)
4. Show ARCHITECTURE-REPORT.md (comprehensive)

**Time:** 2 hours

---

### 4. Troubleshooting

**Goal:** Identify deployment issues

**Steps:**
1. Run analysis
2. Trace connection flow in diagrams
3. Verify RBAC permissions
4. Check namespace isolation

**Time:** 15 minutes

---

## 📈 Performance

| Metric | Value |
|--------|-------|
| **Execution Time** | ~15 seconds |
| **Output Files** | 4 essential files |
| **Storage** | ~10 MB per review |
| **Cleanup** | Automatic |

---

## 🔐 Security Focus

### Banking-Grade Requirements

✅ **No wildcard permissions** - Flagged in RED  
✅ **Namespace isolation** - Organized by namespace  
✅ **RBAC least privilege** - Detailed permission analysis  
✅ **Connection mapping** - Visual relationship tracking  
✅ **Audit trail** - Complete documentation  

### Compliance Standards

- **PCI-DSS** - Network segmentation, access control
- **SOC 2** - Security monitoring, change management
- **ISO 27001** - Risk assessment, security controls

---

## 🛠️ Customization

### Add Custom Checks

Edit `rbac_analyzer.py` to add custom RBAC checks:

```python
def analyze_custom_permissions(self):
    """Add custom permission checks"""
    for role in self.cluster_roles:
        # Custom logic here
        pass
```

### Modify Diagram Colors

Edit `diagram_generator.py` to change colors:

```python
# Namespace colors
f.write(f"    style {namespace} fill:#e1f5ff,stroke:#01579b\n")

# Resource colors
f.write(f"    style {deploy_id} fill:#c8e6c9,stroke:#2e7d32\n")
```

### Add Resource Types

Edit `organize_manifests.py` to add resource types:

```python
kind_map = {
    'customresourcedefinition': 'crds',
    'deployment': 'deployments',
    # Add more here
    'horizontalpodautoscaler': 'hpas',
    'poddisruptionbudget': 'pdbs',
}
```

---

## 📚 Documentation

- **WAVE4-CLEANUP-SUMMARY.md** - Wave-4 cleanup details
- **WAVE5-DIAGRAM-GUIDE.md** - Wave-5 diagram guide
- **README.md** - This file

---

## 🐛 Troubleshooting

### Issue: "helm: command not found"

**Solution:**
```bash
# Install Helm
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
```

### Issue: "yq: command not found"

**Solution:**
```bash
# Install yq
sudo wget -qO /usr/local/bin/yq https://github.com/mikefarah/yq/releases/latest/download/yq_linux_amd64
sudo chmod +x /usr/local/bin/yq
```

### Issue: "ModuleNotFoundError: No module named 'openpyxl'"

**Solution:**
```bash
pip install openpyxl pyyaml
```

### Issue: "Permission denied"

**Solution:**
```bash
chmod +x vendor-product-review.sh
```

---

## 🤝 Contributing

### Adding New Features

1. Create feature branch
2. Implement changes
3. Test with cert-manager
4. Update documentation
5. Submit pull request

### Reporting Issues

Include:
- Helm chart/operator being reviewed
- Error message
- Expected vs actual behavior
- Environment details (OS, Helm version, Python version)

---

## 📝 License

[Your License Here]

---

## 📞 Support

**Contact:** [Your Contact Info]  
**Documentation:** See WAVE4-CLEANUP-SUMMARY.md and WAVE5-DIAGRAM-GUIDE.md  
**Issues:** [Your Issue Tracker]

---

## 🎉 Version History

### Wave-5 (Current)
- ✅ Deployment diagrams (Mermaid + ASCII)
- ✅ Architecture documentation
- ✅ Visual relationship mapping
- ✅ 4 essential output files

### Wave-4
- ✅ Cleanup and optimization
- ✅ Removed unnecessary files
- ✅ Streamlined workflow

### Wave-3
- ✅ Banking-grade security analysis
- ✅ Comprehensive security reports

### Wave-2
- ✅ Namespace-based organization

### Wave-1
- ✅ Basic manifest rendering and organization

---

**Generated by:** vendor-product-review.sh (Wave 1-5)  
**Focus:** RBAC Analysis + Deployment Diagrams  
**Output:** Clean, Visual, Production-Ready 🚀

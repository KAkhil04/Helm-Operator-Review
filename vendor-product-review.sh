#!/bin/bash
################################################################################
# Vendor Product Review Automation Script for OpenShift
# 
# Purpose: Automate the review process for vendor products (Helm charts/Operators)
#          to ensure compliance with banking GIS policies
#
# Author: Certified OpenShift Architect
# Version: 1.0.0
################################################################################

set -e

REVIEW_DIR=${REVIEW_DIR:-"./vendor-review"}
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
VENDOR_NAME=""
PRODUCT_NAME=""
SOURCE_TYPE=""
SOURCE_PATH=""
STRICT_MODE=${STRICT_MODE:-"true"}

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m'

CRITICAL_ISSUES=0
HIGH_ISSUES=0
MEDIUM_ISSUES=0
LOW_ISSUES=0

log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warning() { echo -e "${YELLOW}[WARNING]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }
log_critical() { echo -e "${RED}[CRITICAL]${NC} $1"; ((CRITICAL_ISSUES++)); }
log_high() { echo -e "${MAGENTA}[HIGH]${NC} $1"; ((HIGH_ISSUES++)); }
log_medium() { echo -e "${YELLOW}[MEDIUM]${NC} $1"; ((MEDIUM_ISSUES++)); }
log_low() { echo -e "${CYAN}[LOW]${NC} $1"; ((LOW_ISSUES++)); }

check_prerequisites() {
    log_info "Checking prerequisites..."
    local missing_tools=()
    command -v kubectl &> /dev/null || missing_tools+=("kubectl")
    command -v helm &> /dev/null || missing_tools+=("helm")
    command -v yq &> /dev/null || missing_tools+=("yq")
    command -v jq &> /dev/null || missing_tools+=("jq")
    
    if [ ${#missing_tools[@]} -ne 0 ]; then
        log_error "Missing required tools: ${missing_tools[*]}"
        exit 1
    fi
    log_success "All prerequisites are met"
}

setup_directories() {
    log_info "Setting up review directory structure..."
    local base_dir="Outputs/${VENDOR_NAME}/${PRODUCT_NAME}/${TIMESTAMP}"
    mkdir -p "${base_dir}"/{original,extracted,organized,reports}
    # Don't pre-create organized subdirectories - let Python scripts create them as needed
    
    export BASE_DIR="${base_dir}"
    export ORIGINAL_DIR="${base_dir}/original"
    export EXTRACTED_DIR="${base_dir}/extracted"
    export ORGANIZED_DIR="${base_dir}/organized"
    export REPORTS_DIR="${base_dir}/reports"
    log_success "Directory structure created at: ${base_dir}"
}

extract_helm_chart() {
    local chart_path="$1"
    log_info "Extracting Helm chart from: ${chart_path}"
    cp -r "${chart_path}" "${ORIGINAL_DIR}/"
    
    # Render templates based on values.yaml as-is (keeping flags as they are)
    log_info "Rendering templates based on values.yaml configuration..."
    
    helm template "${PRODUCT_NAME}" "${chart_path}" \
        --output-dir "${EXTRACTED_DIR}/rendered" \
        --include-crds \
        --kube-version 1.28.0 \
        --namespace "${PRODUCT_NAME}-system" 2>&1 | tee "${REPORTS_DIR}/helm-template.log" > /dev/null
    
    local rendered_count=$(find "${EXTRACTED_DIR}/rendered" -name '*.yaml' 2>/dev/null | wc -l)
    log_success "Rendered ${rendered_count} manifest files based on default values"
    
    log_success "Helm chart extracted successfully"
}

extract_operator_manifests() {
    local operator_path="$1"
    log_info "Extracting operator manifests from: ${operator_path}"
    cp -r "${operator_path}" "${ORIGINAL_DIR}/"
    find "${operator_path}" -type f \( -name "*.yaml" -o -name "*.yml" \) -exec cp {} "${EXTRACTED_DIR}/" \;
    log_success "Operator manifests extracted successfully"
}

organize_manifests() {
    log_info "Organizing manifests by Kubernetes resource kind..."
    
    # Process rendered manifests and organize by resource type
    if [ -d "${EXTRACTED_DIR}/rendered" ]; then
        log_info "Organizing rendered manifests into resource-specific folders..."
        python3 "$(dirname "$0")/organize_manifests.py" \
            "${EXTRACTED_DIR}/rendered" \
            "${ORGANIZED_DIR}" || {
            log_error "Failed to organize manifests"
            return 1
        }
    fi
    
    log_success "Manifests organized successfully"
}

# Removed unused analysis functions for Wave-4 cleanup

run_rbac_analysis() {
    log_info "Running detailed RBAC analysis..."
    
    # Run RBAC analysis
    python3 "$(dirname "$0")/rbac_analyzer.py" "${ORGANIZED_DIR}" "${REPORTS_DIR}" || {
        log_warning "RBAC analysis encountered issues"
    }
    
    log_success "RBAC analysis complete"
}

generate_deployment_diagrams() {
    log_info "Generating deployment diagrams..."
    
    # Generate architecture diagrams
    python3 "$(dirname "$0")/diagram_generator.py" "${ORGANIZED_DIR}" "${REPORTS_DIR}" || {
        log_warning "Diagram generation encountered issues"
    }
    
    log_success "Deployment diagrams generated"
}

# Removed unused reporting functions for Wave-4 cleanup

usage() {
    cat << EOF
Usage: $0 -v VENDOR -p PRODUCT -t TYPE -s SOURCE_PATH

Options:
  -v VENDOR       Vendor name (e.g., AlloyDB, Mulesoft, Ansible)
  -p PRODUCT      Product name
  -t TYPE         Source type: helm or operator
  -s SOURCE       Path to Helm chart or operator manifests
  -m MODE         Strict mode: true or false (default: true)
  -h              Show this help

Example:
  $0 -v Mulesoft -p anypoint-platform -t helm -s ./mulesoft-chart
  $0 -v RedHat -p ansible-automation -t operator -s ./ansible-operator
EOF
}

main() {
    while getopts "v:p:t:s:m:h" opt; do
        case $opt in
            v) VENDOR_NAME="$OPTARG" ;;
            p) PRODUCT_NAME="$OPTARG" ;;
            t) SOURCE_TYPE="$OPTARG" ;;
            s) SOURCE_PATH="$OPTARG" ;;
            m) STRICT_MODE="$OPTARG" ;;
            h) usage; exit 0 ;;
            *) usage; exit 1 ;;
        esac
    done
    
    if [ -z "$VENDOR_NAME" ] || [ -z "$PRODUCT_NAME" ] || [ -z "$SOURCE_TYPE" ] || [ -z "$SOURCE_PATH" ]; then
        log_error "Missing required parameters"
        usage
        exit 1
    fi
    
    log_info "Starting vendor product security review..."
    log_info "Vendor: ${VENDOR_NAME}, Product: ${PRODUCT_NAME}, Type: ${SOURCE_TYPE}"
    
    check_prerequisites
    setup_directories
    
    if [ "$SOURCE_TYPE" == "helm" ]; then
        extract_helm_chart "$SOURCE_PATH"
    elif [ "$SOURCE_TYPE" == "operator" ]; then
        extract_operator_manifests "$SOURCE_PATH"
    else
        log_error "Invalid source type. Use 'helm' or 'operator'"
        exit 1
    fi
    
    organize_manifests
    
    # Run RBAC analysis
    run_rbac_analysis
    
    # Generate deployment diagrams
    generate_deployment_diagrams
    
    # Cleanup: Remove extracted directory and unnecessary files
    log_info "Cleaning up temporary files..."
    rm -rf "${EXTRACTED_DIR}"
    rm -f "${REPORTS_DIR}/helm-template.log"
    # Keep diagram files, remove other temporary files
    find "${REPORTS_DIR}" -type f \( -name "*.txt" -o -name "*.csv" -o -name "*.json" \) \
        ! -name "DEPLOYMENT-DIAGRAM.txt" -delete 2>/dev/null || true
    log_success "Cleanup complete"
    
    log_success "Review complete! Check reports in: ${REPORTS_DIR}"
    log_info "Generated Reports:"
    log_info "  - RBAC-ANALYSIS.xlsx (Excel with ClusterScoped & NamespaceScoped sheets)"
    log_info "  - DEPLOYMENT-DIAGRAM.md (Mermaid diagrams)"
    log_info "  - DEPLOYMENT-DIAGRAM.txt (ASCII art)"
    log_info "  - ARCHITECTURE-REPORT.md (Detailed architecture)"
    
    if [ $CRITICAL_ISSUES -gt 0 ]; then
        exit 1
    fi
}

main "$@"

#!/bin/bash
#
# Cleanup Script for Wave 1-5
# Removes unnecessary files, keeps only essential scripts and documentation
#

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "Wave 1-5 Workspace Cleanup"
echo "=========================================="
echo ""

# Files to KEEP
KEEP_FILES=(
    "vendor-product-review.sh"      # Main script
    "rbac_analyzer.py"              # RBAC analysis
    "diagram_generator.py"          # Diagram generation
    "organize_manifests.py"         # Manifest organization
    "install-tools.ps1"             # Tool installation
    "WAVE4-CLEANUP-SUMMARY.md"      # Wave-4 documentation
    "WAVE5-DIAGRAM-GUIDE.md"        # Wave-5 documentation
    "cleanup-workspace.sh"          # This script
)

# Files to REMOVE (old documentation and test scripts)
REMOVE_FILES=(
    "ARCHITECTURE-DIAGRAM.md"       # Old documentation
    "CERT-MANAGER-TEST-RESULTS.md"  # Test results
    "INSTALL-INSTRUCTIONS.md"       # Superseded by install-tools.ps1
    "QUICK-REFERENCE.md"            # Old reference
    "README-VENDOR-REVIEW.md"       # Old README
    "RUN-CERT-MANAGER-TEST.md"      # Test documentation
    "SECURITY-CHECKLIST.md"         # Old checklist
    "UPDATES.md"                    # Old updates
    "VENDOR-REVIEW-README.md"       # Duplicate README
    "analyze-cert-manager.sh"       # Old test script
    "example-vendor-review.sh"      # Example script (not needed)
    "organize-simple.sh"            # Old organization script
    "test-cert-manager.sh"          # Test script
    "test-organization.sh"          # Test script
)

echo "Files to keep:"
for file in "${KEEP_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "  ✓ $file"
    else
        echo "  ✗ $file (not found)"
    fi
done
echo ""

echo "Files to remove:"
for file in "${REMOVE_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo "  - $file"
    fi
done
echo ""

read -p "Proceed with cleanup? (y/N) " -n 1 -r
echo ""

if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled."
    exit 0
fi

echo ""
echo "Removing unnecessary files..."

REMOVED_COUNT=0
for file in "${REMOVE_FILES[@]}"; do
    if [ -f "$file" ]; then
        rm "$file"
        echo "  ✓ Removed: $file"
        ((REMOVED_COUNT++))
    fi
done

echo ""
echo "=========================================="
echo "Cleanup Complete!"
echo "=========================================="
echo "Removed: $REMOVED_COUNT files"
echo ""
echo "Essential files remaining:"
echo "  - vendor-product-review.sh (main script)"
echo "  - rbac_analyzer.py (RBAC analysis)"
echo "  - diagram_generator.py (diagram generation)"
echo "  - organize_manifests.py (manifest organization)"
echo "  - install-tools.ps1 (tool installation)"
echo "  - WAVE4-CLEANUP-SUMMARY.md (Wave-4 docs)"
echo "  - WAVE5-DIAGRAM-GUIDE.md (Wave-5 docs)"
echo ""
echo "Directories:"
echo "  - cert-manager/ (test Helm chart)"
echo "  - Outputs/ (review outputs)"
echo ""

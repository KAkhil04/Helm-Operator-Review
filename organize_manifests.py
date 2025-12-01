#!/usr/bin/env python3
"""
Organize Kubernetes manifests by kind
Splits multi-document YAML files and organizes them into folders
"""

import os
import sys
import yaml
from pathlib import Path

def organize_manifests(extracted_dir, organized_dir):
    """Organize manifests by Kubernetes kind"""
    
    # Don't pre-create folders - create them only when needed
    manifest_count = 0
    
    # Process all YAML files
    for yaml_file in Path(extracted_dir).rglob('*.yaml'):
        if not yaml_file.is_file():
            continue
            
        try:
            with open(yaml_file, 'r') as f:
                # Load all documents from the YAML file
                documents = list(yaml.safe_load_all(f))
                
            for doc in documents:
                if not doc or not isinstance(doc, dict):
                    continue
                    
                kind = doc.get('kind')
                metadata = doc.get('metadata', {})
                name = metadata.get('name')
                
                if not kind or not name:
                    continue
                
                # Determine target directory
                kind_lower = kind.lower()
                
                kind_map = {
                    'customresourcedefinition': 'crds',
                    'deployment': 'deployments',
                    'statefulset': 'statefulsets',
                    'daemonset': 'daemonsets',
                    'service': 'services',
                    'configmap': 'configmaps',
                    'secret': 'secrets',
                    'serviceaccount': 'serviceaccounts',
                    'role': 'roles',
                    'rolebinding': 'rolebindings',
                    'clusterrole': 'clusterroles',
                    'clusterrolebinding': 'clusterrolebindings',
                    'networkpolicy': 'networkpolicies',
                    'ingress': 'ingresses',
                    'persistentvolumeclaim': 'pvcs',
                    'job': 'jobs',
                    'cronjob': 'cronjobs',
                    'securitycontextconstraints': 'securitycontextconstraints',
                    'mutatingwebhookconfiguration': 'webhooks',
                    'validatingwebhookconfiguration': 'webhooks',
                    'podsecuritypolicy': 'podsecuritypolicies',
                    'poddisruptionbudget': 'poddisruptionbudgets',
                    'servicemonitor': 'servicemonitors',
                    'podmonitor': 'podmonitors',
                }
                
                target_dir = kind_map.get(kind_lower, 'others')
                
                # Get namespace from metadata
                namespace = metadata.get('namespace', 'cluster-wide')
                if not namespace or namespace == 'null':
                    namespace = 'cluster-wide'
                
                # Create namespace subfolder within resource type folder
                target_path = Path(organized_dir, target_dir, namespace)
                target_path.mkdir(parents=True, exist_ok=True)
                
                # Create safe filename
                safe_name = name.replace(':', '-').replace('/', '-')
                output_file = target_path / f"{safe_name}.yaml"
                
                # Write the document
                with open(output_file, 'w') as f:
                    yaml.dump(doc, f, default_flow_style=False, sort_keys=False)
                
                manifest_count += 1
                print(f"  Organized: {kind} - {name}")
                
        except Exception as e:
            print(f"Error processing {yaml_file}: {e}", file=sys.stderr)
            continue
    
    return manifest_count

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: organize_manifests.py <extracted_dir> <organized_dir>")
        sys.exit(1)
    
    extracted_dir = sys.argv[1]
    organized_dir = sys.argv[2]
    
    print(f"Organizing manifests from {extracted_dir}...")
    count = organize_manifests(extracted_dir, organized_dir)
    print(f"Organized {count} manifests by kind")

#!/usr/bin/env python3
"""
Deployment Diagram Generator for Kubernetes/OpenShift
Generates visual diagrams showing resource relationships and connections
"""

import sys
import yaml
from pathlib import Path
from collections import defaultdict

class DiagramGenerator:
    def __init__(self, organized_dir, reports_dir):
        self.organized_dir = Path(organized_dir)
        self.reports_dir = Path(reports_dir)
        self.resources = defaultdict(lambda: defaultdict(list))
        self.connections = []
        self.service_accounts = {}
        self.services = {}
        
    def analyze_all(self):
        """Analyze all resources and generate diagrams"""
        print("Generating deployment diagrams...")
        
        # Collect all resources
        self.collect_deployments()
        self.collect_services()
        self.collect_service_accounts()
        self.collect_roles()  # Collect roles for namespace visibility
        self.collect_rbac()
        self.collect_webhooks()
        self.collect_jobs()
        
        # Generate diagrams
        self.generate_mermaid_diagram()
        self.generate_ascii_diagram()
        self.generate_markdown_report()
        
        print(f"\nDiagram generation complete!")
        
    def collect_deployments(self):
        """Collect Deployment resources"""
        print("  Analyzing Deployments...")
        
        deploy_dir = self.organized_dir / 'deployments'
        if not deploy_dir.exists():
            return
        
        for yaml_file in deploy_dir.rglob('*.yaml'):
            with open(yaml_file) as f:
                try:
                    deploy = yaml.safe_load(f)
                    if not deploy:
                        continue
                    
                    name = deploy.get('metadata', {}).get('name', 'unknown')
                    namespace = deploy.get('metadata', {}).get('namespace', 'default')
                    
                    # Get ServiceAccount
                    sa = deploy.get('spec', {}).get('template', {}).get('spec', {}).get('serviceAccountName', 'default')
                    
                    # Get container info
                    containers = deploy.get('spec', {}).get('template', {}).get('spec', {}).get('containers', [])
                    container_names = [c.get('name', 'unknown') for c in containers]
                    
                    self.resources[namespace]['deployments'].append({
                        'name': name,
                        'serviceAccount': sa,
                        'containers': container_names,
                        'replicas': deploy.get('spec', {}).get('replicas', 1)
                    })
                    
                    # Connection: Deployment -> ServiceAccount
                    self.connections.append({
                        'from': f"Deployment/{name}",
                        'to': f"ServiceAccount/{sa}",
                        'namespace': namespace,
                        'type': 'uses'
                    })
                    
                except Exception as e:
                    print(f"    Error analyzing {yaml_file}: {e}")
    
    def collect_services(self):
        """Collect Service resources"""
        print("  Analyzing Services...")
        
        svc_dir = self.organized_dir / 'services'
        if not svc_dir.exists():
            return
        
        for yaml_file in svc_dir.rglob('*.yaml'):
            with open(yaml_file) as f:
                try:
                    svc = yaml.safe_load(f)
                    if not svc:
                        continue
                    
                    name = svc.get('metadata', {}).get('name', 'unknown')
                    namespace = svc.get('metadata', {}).get('namespace', 'default')
                    
                    selector = svc.get('spec', {}).get('selector', {})
                    ports = svc.get('spec', {}).get('ports', [])
                    svc_type = svc.get('spec', {}).get('type', 'ClusterIP')
                    
                    self.resources[namespace]['services'].append({
                        'name': name,
                        'type': svc_type,
                        'selector': selector,
                        'ports': [p.get('port') for p in ports]
                    })
                    
                    self.services[name] = {
                        'namespace': namespace,
                        'selector': selector
                    }
                    
                except Exception as e:
                    print(f"    Error analyzing {yaml_file}: {e}")
    
    def collect_service_accounts(self):
        """Collect ServiceAccount resources"""
        print("  Analyzing ServiceAccounts...")
        
        sa_dir = self.organized_dir / 'serviceaccounts'
        if not sa_dir.exists():
            return
        
        for yaml_file in sa_dir.rglob('*.yaml'):
            with open(yaml_file) as f:
                try:
                    sa = yaml.safe_load(f)
                    if not sa:
                        continue
                    
                    name = sa.get('metadata', {}).get('name', 'unknown')
                    namespace = sa.get('metadata', {}).get('namespace', 'default')
                    
                    self.resources[namespace]['serviceaccounts'].append({
                        'name': name
                    })
                    
                    self.service_accounts[name] = namespace
                    
                except Exception as e:
                    print(f"    Error analyzing {yaml_file}: {e}")
    
    def collect_roles(self):
        """Collect Role resources for namespace visibility"""
        print("  Analyzing Roles...")
        
        role_dir = self.organized_dir / 'roles'
        if not role_dir.exists():
            return
        
        for yaml_file in role_dir.rglob('*.yaml'):
            with open(yaml_file) as f:
                try:
                    role = yaml.safe_load(f)
                    if not role:
                        continue
                    
                    name = role.get('metadata', {}).get('name', 'unknown')
                    namespace = role.get('metadata', {}).get('namespace', 'unknown')
                    
                    # Add to resources for namespace visibility
                    self.resources[namespace]['roles'].append({
                        'name': name
                    })
                    
                except Exception as e:
                    print(f"    Error analyzing {yaml_file}: {e}")
    
    def collect_rbac(self):
        """Collect RBAC resources and create connections"""
        print("  Analyzing RBAC...")
        
        # ClusterRoleBindings
        crb_dir = self.organized_dir / 'clusterrolebindings'
        if crb_dir.exists():
            for yaml_file in crb_dir.rglob('*.yaml'):
                with open(yaml_file) as f:
                    try:
                        crb = yaml.safe_load(f)
                        if not crb:
                            continue
                        
                        binding_name = crb.get('metadata', {}).get('name', 'unknown')
                        role_ref = crb.get('roleRef', {})
                        subjects = crb.get('subjects', [])
                        
                        for subject in subjects:
                            if subject.get('kind') == 'ServiceAccount':
                                sa_name = subject.get('name')
                                sa_namespace = subject.get('namespace', 'default')
                                role_name = role_ref.get('name')
                                
                                # Connection: ServiceAccount -> ClusterRole
                                self.connections.append({
                                    'from': f"ServiceAccount/{sa_name}",
                                    'to': f"ClusterRole/{role_name}",
                                    'namespace': sa_namespace,
                                    'type': 'bound-to',
                                    'binding': binding_name
                                })
                        
                    except Exception as e:
                        print(f"    Error analyzing {yaml_file}: {e}")
        
        # RoleBindings
        rb_dir = self.organized_dir / 'rolebindings'
        if rb_dir.exists():
            for yaml_file in rb_dir.rglob('*.yaml'):
                with open(yaml_file) as f:
                    try:
                        rb = yaml.safe_load(f)
                        if not rb:
                            continue
                        
                        binding_name = rb.get('metadata', {}).get('name', 'unknown')
                        binding_namespace = rb.get('metadata', {}).get('namespace', 'default')
                        role_ref = rb.get('roleRef', {})
                        subjects = rb.get('subjects', [])
                        
                        for subject in subjects:
                            if subject.get('kind') == 'ServiceAccount':
                                sa_name = subject.get('name')
                                sa_namespace = subject.get('namespace', 'default')
                                role_name = role_ref.get('name')
                                
                                # Connection: ServiceAccount -> Role
                                self.connections.append({
                                    'from': f"ServiceAccount/{sa_name}",
                                    'to': f"Role/{role_name}",
                                    'namespace': sa_namespace,
                                    'target_namespace': binding_namespace,
                                    'type': 'bound-to',
                                    'binding': binding_name
                                })
                        
                    except Exception as e:
                        print(f"    Error analyzing {yaml_file}: {e}")
    
    def collect_webhooks(self):
        """Collect Webhook resources"""
        print("  Analyzing Webhooks...")
        
        webhook_dir = self.organized_dir / 'webhooks'
        if not webhook_dir.exists():
            return
        
        for yaml_file in webhook_dir.rglob('*.yaml'):
            with open(yaml_file) as f:
                try:
                    webhook = yaml.safe_load(f)
                    if not webhook:
                        continue
                    
                    name = webhook.get('metadata', {}).get('name', 'unknown')
                    kind = webhook.get('kind', 'Webhook')
                    
                    webhooks = webhook.get('webhooks', [])
                    for wh in webhooks:
                        client_config = wh.get('clientConfig', {})
                        service = client_config.get('service', {})
                        svc_name = service.get('name')
                        svc_namespace = service.get('namespace')
                        
                        if svc_name:
                            # Connection: Webhook -> Service
                            self.connections.append({
                                'from': f"{kind}/{name}",
                                'to': f"Service/{svc_name}",
                                'namespace': svc_namespace,
                                'type': 'calls'
                            })
                    
                    self.resources['cluster-wide']['webhooks'].append({
                        'name': name,
                        'kind': kind
                    })
                    
                except Exception as e:
                    print(f"    Error analyzing {yaml_file}: {e}")
    
    def collect_jobs(self):
        """Collect Job resources"""
        print("  Analyzing Jobs...")
        
        job_dir = self.organized_dir / 'jobs'
        if not job_dir.exists():
            return
        
        for yaml_file in job_dir.rglob('*.yaml'):
            with open(yaml_file) as f:
                try:
                    job = yaml.safe_load(f)
                    if not job:
                        continue
                    
                    name = job.get('metadata', {}).get('name', 'unknown')
                    namespace = job.get('metadata', {}).get('namespace', 'default')
                    
                    # Get ServiceAccount
                    sa = job.get('spec', {}).get('template', {}).get('spec', {}).get('serviceAccountName', 'default')
                    
                    self.resources[namespace]['jobs'].append({
                        'name': name,
                        'serviceAccount': sa
                    })
                    
                    # Connection: Job -> ServiceAccount
                    self.connections.append({
                        'from': f"Job/{name}",
                        'to': f"ServiceAccount/{sa}",
                        'namespace': namespace,
                        'type': 'uses'
                    })
                    
                except Exception as e:
                    print(f"    Error analyzing {yaml_file}: {e}")
    
    def generate_mermaid_diagram(self):
        """Generate Mermaid diagram"""
        report_file = self.reports_dir / 'DEPLOYMENT-DIAGRAM.md'
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("# Deployment Architecture Diagram\n\n")
            f.write("## Mermaid Diagram\n\n")
            f.write("```mermaid\n")
            f.write("graph TB\n\n")
            
            # Define subgraphs for each namespace
            for namespace, resources in sorted(self.resources.items()):
                if namespace == 'cluster-wide':
                    continue
                
                f.write(f"    subgraph {namespace}[\"🏢 Namespace: {namespace}\"]\n")
                
                # Deployments
                for deploy in resources.get('deployments', []):
                    deploy_id = f"{namespace}_deploy_{deploy['name'].replace('-', '_')}"
                    f.write(f"        {deploy_id}[\"📦 Deployment<br/>{deploy['name']}<br/>Replicas: {deploy['replicas']}\"]\n")
                
                # Services
                for svc in resources.get('services', []):
                    svc_id = f"{namespace}_svc_{svc['name'].replace('-', '_')}"
                    ports = ', '.join(str(p) for p in svc['ports'])
                    f.write(f"        {svc_id}[\"🌐 Service<br/>{svc['name']}<br/>Type: {svc['type']}<br/>Ports: {ports}\"]\n")
                
                # ServiceAccounts
                for sa in resources.get('serviceaccounts', []):
                    sa_id = f"{namespace}_sa_{sa['name'].replace('-', '_')}"
                    f.write(f"        {sa_id}[\"👤 ServiceAccount<br/>{sa['name']}\"]\n")
                
                # Jobs
                for job in resources.get('jobs', []):
                    job_id = f"{namespace}_job_{job['name'].replace('-', '_')}"
                    f.write(f"        {job_id}[\"⚙️ Job<br/>{job['name']}\"]\n")
                
                # Roles (for RBAC-only namespaces like kube-system)
                for role in resources.get('roles', []):
                    role_id = f"{namespace}_role_{role['name'].replace('-', '_').replace(':', '_')}"
                    f.write(f"        {role_id}[\"🔒 Role<br/>{role['name']}\"]\n")
                
                f.write("    end\n\n")
            
            # Cluster-wide resources
            if 'cluster-wide' in self.resources:
                f.write("    subgraph cluster_wide[\"🌍 Cluster-Wide Resources\"]\n")
                
                # Webhooks
                for webhook in self.resources['cluster-wide'].get('webhooks', []):
                    wh_id = f"cluster_webhook_{webhook['name'].replace('-', '_')}"
                    f.write(f"        {wh_id}[\"🔗 {webhook['kind']}<br/>{webhook['name']}\"]\n")
                
                f.write("    end\n\n")
            
            # Connections
            f.write("    %% Connections\n")
            for conn in self.connections:
                from_parts = conn['from'].split('/')
                to_parts = conn['to'].split('/')
                
                from_type = from_parts[0].lower()
                from_name = from_parts[1].replace('-', '_')
                to_type = to_parts[0].lower()
                to_name = to_parts[1].replace('-', '_')
                
                namespace = conn.get('namespace', 'default')
                target_namespace = conn.get('target_namespace', namespace)
                
                if from_type == 'deployment':
                    from_id = f"{namespace}_deploy_{from_name}"
                elif from_type == 'job':
                    from_id = f"{namespace}_job_{from_name}"
                elif from_type == 'mutatingwebhookconfiguration' or from_type == 'validatingwebhookconfiguration':
                    from_id = f"cluster_webhook_{from_name}"
                else:
                    from_id = f"{namespace}_{from_type}_{from_name}"
                
                if to_type == 'serviceaccount':
                    to_id = f"{namespace}_sa_{to_name}"
                elif to_type == 'service':
                    to_id = f"{target_namespace}_svc_{to_name}"
                elif to_type == 'clusterrole' or to_type == 'role':
                    # RBAC connections shown separately
                    continue
                else:
                    to_id = f"{target_namespace}_{to_type}_{to_name}"
                
                conn_type = conn.get('type', 'uses')
                if conn_type == 'uses':
                    f.write(f"    {from_id} -->|uses| {to_id}\n")
                elif conn_type == 'calls':
                    f.write(f"    {from_id} -.->|calls| {to_id}\n")
            
            f.write("\n```\n\n")
            
            # Add RBAC connections section
            f.write("## RBAC Connections\n\n")
            f.write("```mermaid\n")
            f.write("graph LR\n\n")
            
            # ServiceAccounts
            sa_added = set()
            for conn in self.connections:
                if conn.get('type') == 'bound-to':
                    from_parts = conn['from'].split('/')
                    to_parts = conn['to'].split('/')
                    
                    sa_name = from_parts[1]
                    sa_namespace = conn.get('namespace', 'default')
                    role_type = to_parts[0]
                    role_name = to_parts[1]
                    
                    sa_id = f"sa_{sa_name.replace('-', '_')}_{sa_namespace.replace('-', '_')}"
                    role_id = f"role_{role_name.replace('-', '_')}"
                    
                    if sa_id not in sa_added:
                        f.write(f"    {sa_id}[\"👤 SA: {sa_name}<br/>NS: {sa_namespace}\"]\n")
                        sa_added.add(sa_id)
                    
                    if role_type == 'ClusterRole':
                        f.write(f"    {role_id}[\"🔐 ClusterRole<br/>{role_name}\"]\n")
                        f.write(f"    {sa_id} -->|bound via<br/>{conn.get('binding', 'unknown')}| {role_id}\n")
                    else:
                        target_ns = conn.get('target_namespace', 'default')
                        f.write(f"    {role_id}[\"🔒 Role<br/>{role_name}<br/>NS: {target_ns}\"]\n")
                        f.write(f"    {sa_id} -->|bound via<br/>{conn.get('binding', 'unknown')}| {role_id}\n")
            
            f.write("\n```\n\n")
        
        print(f"  Generated: {report_file}")
    
    def generate_ascii_diagram(self):
        """Generate ASCII art diagram"""
        report_file = self.reports_dir / 'DEPLOYMENT-DIAGRAM.txt'
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("DEPLOYMENT ARCHITECTURE DIAGRAM\n")
            f.write("=" * 80 + "\n\n")
            
            for namespace, resources in sorted(self.resources.items()):
                f.write(f"\n{'=' * 80}\n")
                f.write(f"NAMESPACE: {namespace}\n")
                f.write(f"{'=' * 80}\n\n")
                
                # Deployments
                if resources.get('deployments'):
                    f.write("DEPLOYMENTS:\n")
                    f.write("-" * 80 + "\n")
                    for deploy in resources['deployments']:
                        f.write(f"  📦 {deploy['name']}\n")
                        f.write(f"     ├─ Replicas: {deploy['replicas']}\n")
                        f.write(f"     ├─ ServiceAccount: {deploy['serviceAccount']}\n")
                        f.write(f"     └─ Containers: {', '.join(deploy['containers'])}\n")
                    f.write("\n")
                
                # Services
                if resources.get('services'):
                    f.write("SERVICES:\n")
                    f.write("-" * 80 + "\n")
                    for svc in resources['services']:
                        f.write(f"  🌐 {svc['name']}\n")
                        f.write(f"     ├─ Type: {svc['type']}\n")
                        f.write(f"     ├─ Ports: {', '.join(str(p) for p in svc['ports'])}\n")
                        f.write(f"     └─ Selector: {svc['selector']}\n")
                    f.write("\n")
                
                # ServiceAccounts
                if resources.get('serviceaccounts'):
                    f.write("SERVICE ACCOUNTS:\n")
                    f.write("-" * 80 + "\n")
                    for sa in resources['serviceaccounts']:
                        f.write(f"  👤 {sa['name']}\n")
                        
                        # Find RBAC bindings
                        rbac_bindings = [c for c in self.connections 
                                        if c.get('from') == f"ServiceAccount/{sa['name']}" 
                                        and c.get('type') == 'bound-to']
                        
                        if rbac_bindings:
                            f.write(f"     └─ RBAC Bindings:\n")
                            for binding in rbac_bindings:
                                f.write(f"        ├─ {binding['to']} (via {binding.get('binding', 'unknown')})\n")
                    f.write("\n")
                
                # Jobs
                if resources.get('jobs'):
                    f.write("JOBS:\n")
                    f.write("-" * 80 + "\n")
                    for job in resources['jobs']:
                        f.write(f"  ⚙️ {job['name']}\n")
                        f.write(f"     └─ ServiceAccount: {job['serviceAccount']}\n")
                    f.write("\n")
                
                # Roles (for RBAC-only namespaces like kube-system)
                if resources.get('roles'):
                    f.write("ROLES:\n")
                    f.write("-" * 80 + "\n")
                    for role in resources['roles']:
                        f.write(f"  🔒 {role['name']}\n")
                        
                        # Find RoleBindings that reference this role
                        role_bindings = [c for c in self.connections 
                                        if c.get('to') == f"Role/{role['name']}" 
                                        and c.get('type') == 'bound-to'
                                        and c.get('target_namespace') == namespace]
                        
                        if role_bindings:
                            f.write(f"     └─ Bound to:\n")
                            for binding in role_bindings:
                                sa_name = binding['from'].split('/')[1]
                                f.write(f"        ├─ ServiceAccount/{sa_name} (via {binding.get('binding', 'unknown')})\n")
                    f.write("\n")
            
            # Cluster-wide resources
            if 'cluster-wide' in self.resources:
                f.write(f"\n{'=' * 80}\n")
                f.write("CLUSTER-WIDE RESOURCES\n")
                f.write(f"{'=' * 80}\n\n")
                
                if self.resources['cluster-wide'].get('webhooks'):
                    f.write("WEBHOOKS:\n")
                    f.write("-" * 80 + "\n")
                    for webhook in self.resources['cluster-wide']['webhooks']:
                        f.write(f"  🔗 {webhook['kind']}: {webhook['name']}\n")
                        
                        # Find webhook connections
                        webhook_conns = [c for c in self.connections 
                                        if c.get('from').endswith(f"/{webhook['name']}")]
                        
                        if webhook_conns:
                            for conn in webhook_conns:
                                f.write(f"     └─ Calls: {conn['to']} in {conn.get('namespace', 'unknown')}\n")
                    f.write("\n")
            
            # Connection summary
            f.write(f"\n{'=' * 80}\n")
            f.write("CONNECTION SUMMARY\n")
            f.write(f"{'=' * 80}\n\n")
            
            for conn in self.connections:
                conn_type = conn.get('type', 'unknown')
                namespace = conn.get('namespace', 'unknown')
                
                if conn_type == 'uses':
                    f.write(f"  {conn['from']} --uses--> {conn['to']} (NS: {namespace})\n")
                elif conn_type == 'calls':
                    f.write(f"  {conn['from']} --calls--> {conn['to']} (NS: {namespace})\n")
                elif conn_type == 'bound-to':
                    f.write(f"  {conn['from']} --bound-to--> {conn['to']} via {conn.get('binding', 'unknown')} (NS: {namespace})\n")
        
        print(f"  Generated: {report_file}")
    
    def generate_markdown_report(self):
        """Generate detailed markdown report"""
        report_file = self.reports_dir / 'ARCHITECTURE-REPORT.md'
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("# Architecture Report\n\n")
            f.write("## Overview\n\n")
            
            total_namespaces = len([ns for ns in self.resources.keys() if ns != 'cluster-wide'])
            total_deployments = sum(len(r.get('deployments', [])) for r in self.resources.values())
            total_services = sum(len(r.get('services', [])) for r in self.resources.values())
            total_sa = sum(len(r.get('serviceaccounts', [])) for r in self.resources.values())
            total_jobs = sum(len(r.get('jobs', [])) for r in self.resources.values())
            
            f.write(f"- **Namespaces:** {total_namespaces}\n")
            f.write(f"- **Deployments:** {total_deployments}\n")
            f.write(f"- **Services:** {total_services}\n")
            f.write(f"- **ServiceAccounts:** {total_sa}\n")
            f.write(f"- **Jobs:** {total_jobs}\n")
            f.write(f"- **Connections:** {len(self.connections)}\n\n")
            
            f.write("## Namespace Details\n\n")
            
            for namespace, resources in sorted(self.resources.items()):
                if namespace == 'cluster-wide':
                    continue
                
                f.write(f"### Namespace: `{namespace}`\n\n")
                
                if resources.get('deployments'):
                    f.write("#### Deployments\n\n")
                    f.write("| Name | Replicas | ServiceAccount | Containers |\n")
                    f.write("|------|----------|----------------|------------|\n")
                    for deploy in resources['deployments']:
                        containers = '<br/>'.join(deploy['containers'])
                        f.write(f"| {deploy['name']} | {deploy['replicas']} | {deploy['serviceAccount']} | {containers} |\n")
                    f.write("\n")
                
                if resources.get('services'):
                    f.write("#### Services\n\n")
                    f.write("| Name | Type | Ports | Selector |\n")
                    f.write("|------|------|-------|----------|\n")
                    for svc in resources['services']:
                        ports = ', '.join(str(p) for p in svc['ports'])
                        selector = str(svc['selector'])
                        f.write(f"| {svc['name']} | {svc['type']} | {ports} | {selector} |\n")
                    f.write("\n")
                
                if resources.get('serviceaccounts'):
                    f.write("#### ServiceAccounts\n\n")
                    for sa in resources['serviceaccounts']:
                        f.write(f"- **{sa['name']}**\n")
                        
                        # Find RBAC bindings
                        rbac_bindings = [c for c in self.connections 
                                        if c.get('from') == f"ServiceAccount/{sa['name']}" 
                                        and c.get('type') == 'bound-to']
                        
                        if rbac_bindings:
                            f.write("  - RBAC Bindings:\n")
                            for binding in rbac_bindings:
                                f.write(f"    - {binding['to']} (via `{binding.get('binding', 'unknown')}`)\n")
                    f.write("\n")
        
        print(f"  Generated: {report_file}")

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: diagram_generator.py <organized_dir> <reports_dir>")
        sys.exit(1)
    
    organized_dir = sys.argv[1]
    reports_dir = sys.argv[2]
    
    generator = DiagramGenerator(organized_dir, reports_dir)
    generator.analyze_all()

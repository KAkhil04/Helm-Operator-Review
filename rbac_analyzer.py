#!/usr/bin/env python3
"""
RBAC Analyzer for Kubernetes/OpenShift
Generates detailed RBAC analysis in Excel format with separate sheets
"""

import sys
import yaml
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

class RBACAnalyzer:
    def __init__(self, organized_dir, reports_dir):
        self.organized_dir = Path(organized_dir)
        self.reports_dir = Path(reports_dir)
        self.cluster_roles = []
        self.cluster_role_bindings = []
        self.roles = []
        self.role_bindings = []
        
    def analyze_all(self):
        """Run RBAC analysis"""
        print("Running RBAC analysis...")
        
        self.analyze_cluster_roles()
        self.analyze_cluster_role_bindings()
        self.analyze_roles()
        self.analyze_role_bindings()
        
        self.generate_excel_report()
        
        print(f"\nRBAC analysis complete!")
        print(f"  ClusterRoles: {len(self.cluster_roles)}")
        print(f"  ClusterRoleBindings: {len(self.cluster_role_bindings)}")
        print(f"  Roles: {len(self.roles)}")
        print(f"  RoleBindings: {len(self.role_bindings)}")
    
    def analyze_cluster_roles(self):
        """Analyze ClusterRole resources"""
        print("  Analyzing ClusterRoles...")
        
        cr_dir = self.organized_dir / 'clusterroles'
        if not cr_dir.exists():
            return
        
        for yaml_file in cr_dir.rglob('*.yaml'):
            with open(yaml_file) as f:
                try:
                    cr = yaml.safe_load(f)
                    if not cr:
                        continue
                    
                    name = cr.get('metadata', {}).get('name', 'unknown')
                    
                    # Process each rule
                    for rule in cr.get('rules', []):
                        api_groups = rule.get('apiGroups', [''])
                        resources = rule.get('resources', [''])
                        verbs = rule.get('verbs', [''])
                        resource_names = rule.get('resourceNames', [])
                        
                        # Create a row for each combination
                        for api_group in api_groups:
                            for resource in resources:
                                self.cluster_roles.append({
                                    'ClusterRole Name': name,
                                    'API Group': api_group if api_group else 'core',
                                    'Resource': resource,
                                    'Verbs': ', '.join(verbs),
                                    'Resource Names': ', '.join(resource_names) if resource_names else 'All'
                                })
                
                except Exception as e:
                    print(f"    Error analyzing {yaml_file}: {e}")
    
    def analyze_cluster_role_bindings(self):
        """Analyze ClusterRoleBinding resources"""
        print("  Analyzing ClusterRoleBindings...")
        
        crb_dir = self.organized_dir / 'clusterrolebindings'
        if not crb_dir.exists():
            return
        
        for yaml_file in crb_dir.rglob('*.yaml'):
            with open(yaml_file) as f:
                try:
                    crb = yaml.safe_load(f)
                    if not crb:
                        continue
                    
                    binding_name = crb.get('metadata', {}).get('name', 'unknown')
                    role_ref = crb.get('roleRef', {})
                    subjects = crb.get('subjects', [])
                    
                    # Create a row for each subject
                    for subject in subjects:
                        self.cluster_role_bindings.append({
                            'ClusterRoleBinding Name': binding_name,
                            'Subject Kind': subject.get('kind', ''),
                            'Subject Name': subject.get('name', ''),
                            'Subject Namespace': subject.get('namespace', 'N/A'),
                            'Subject API Group': subject.get('apiGroup', ''),
                            'RoleRef Kind': role_ref.get('kind', ''),
                            'RoleRef Name': role_ref.get('name', ''),
                            'RoleRef API Group': role_ref.get('apiGroup', '')
                        })
                
                except Exception as e:
                    print(f"    Error analyzing {yaml_file}: {e}")
    
    def analyze_roles(self):
        """Analyze Role resources"""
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
                    
                    # Process each rule
                    for rule in role.get('rules', []):
                        api_groups = rule.get('apiGroups', [''])
                        resources = rule.get('resources', [''])
                        verbs = rule.get('verbs', [''])
                        resource_names = rule.get('resourceNames', [])
                        
                        # Create a row for each combination
                        for api_group in api_groups:
                            for resource in resources:
                                self.roles.append({
                                    'Role Name': name,
                                    'Namespace': namespace,
                                    'API Group': api_group if api_group else 'core',
                                    'Resource': resource,
                                    'Verbs': ', '.join(verbs),
                                    'Resource Names': ', '.join(resource_names) if resource_names else 'All'
                                })
                
                except Exception as e:
                    print(f"    Error analyzing {yaml_file}: {e}")
    
    def analyze_role_bindings(self):
        """Analyze RoleBinding resources"""
        print("  Analyzing RoleBindings...")
        
        rb_dir = self.organized_dir / 'rolebindings'
        if not rb_dir.exists():
            return
        
        for yaml_file in rb_dir.rglob('*.yaml'):
            with open(yaml_file) as f:
                try:
                    rb = yaml.safe_load(f)
                    if not rb:
                        continue
                    
                    binding_name = rb.get('metadata', {}).get('name', 'unknown')
                    namespace = rb.get('metadata', {}).get('namespace', 'unknown')
                    role_ref = rb.get('roleRef', {})
                    subjects = rb.get('subjects', [])
                    
                    # Create a row for each subject
                    for subject in subjects:
                        self.role_bindings.append({
                            'RoleBinding Name': binding_name,
                            'Namespace': namespace,
                            'Subject Kind': subject.get('kind', ''),
                            'Subject Name': subject.get('name', ''),
                            'Subject Namespace': subject.get('namespace', 'N/A'),
                            'Subject API Group': subject.get('apiGroup', ''),
                            'RoleRef Kind': role_ref.get('kind', ''),
                            'RoleRef Name': role_ref.get('name', ''),
                            'RoleRef API Group': role_ref.get('apiGroup', '')
                        })
                
                except Exception as e:
                    print(f"    Error analyzing {yaml_file}: {e}")
    
    def generate_excel_report(self):
        """Generate Excel report with separate sheets"""
        report_file = self.reports_dir / 'RBAC-ANALYSIS.xlsx'
        
        wb = openpyxl.Workbook()
        
        # Remove default sheet
        if 'Sheet' in wb.sheetnames:
            wb.remove(wb['Sheet'])
        
        # Create ClusterScoped sheet
        self._create_cluster_scoped_sheet(wb)
        
        # Create NamespaceScoped sheet
        self._create_namespace_scoped_sheet(wb)
        
        # Save workbook
        wb.save(report_file)
        print(f"  Generated: {report_file}")
    
    def _create_cluster_scoped_sheet(self, wb):
        """Create ClusterScoped sheet with ClusterRoles and ClusterRoleBindings"""
        ws = wb.create_sheet("ClusterScoped")
        
        # Header styling
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        # Section 1: ClusterRoles
        ws['A1'] = 'CLUSTERROLES'
        ws['A1'].font = Font(bold=True, size=14)
        ws['A1'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws['A1'].font = Font(bold=True, size=14, color="FFFFFF")
        ws.merge_cells('A1:E1')
        
        # ClusterRole headers
        cr_headers = ['ClusterRole Name', 'API Group', 'Resource', 'Verbs', 'Resource Names']
        for col_num, header in enumerate(cr_headers, 1):
            cell = ws.cell(row=2, column=col_num)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # ClusterRole data
        row_num = 3
        for cr in self.cluster_roles:
            ws.cell(row=row_num, column=1, value=cr['ClusterRole Name'])
            ws.cell(row=row_num, column=2, value=cr['API Group'])
            ws.cell(row=row_num, column=3, value=cr['Resource'])
            ws.cell(row=row_num, column=4, value=cr['Verbs'])
            ws.cell(row=row_num, column=5, value=cr['Resource Names'])
            
            # Highlight wildcards in red
            if '*' in cr['Resource'] or '*' in cr['Verbs']:
                for col in range(1, 6):
                    ws.cell(row=row_num, column=col).fill = PatternFill(
                        start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
                    )
            
            row_num += 1
        
        # Add spacing
        row_num += 2
        
        # Section 2: ClusterRoleBindings
        ws.cell(row=row_num, column=1, value='CLUSTERROLEBINDINGS')
        ws.cell(row=row_num, column=1).font = Font(bold=True, size=14, color="FFFFFF")
        ws.cell(row=row_num, column=1).fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws.merge_cells(f'A{row_num}:H{row_num}')
        row_num += 1
        
        # ClusterRoleBinding headers
        crb_headers = [
            'ClusterRoleBinding Name', 'Subject Kind', 'Subject Name', 'Subject Namespace',
            'Subject API Group', 'RoleRef Kind', 'RoleRef Name', 'RoleRef API Group'
        ]
        for col_num, header in enumerate(crb_headers, 1):
            cell = ws.cell(row=row_num, column=col_num)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        row_num += 1
        
        # ClusterRoleBinding data
        for crb in self.cluster_role_bindings:
            ws.cell(row=row_num, column=1, value=crb['ClusterRoleBinding Name'])
            ws.cell(row=row_num, column=2, value=crb['Subject Kind'])
            ws.cell(row=row_num, column=3, value=crb['Subject Name'])
            ws.cell(row=row_num, column=4, value=crb['Subject Namespace'])
            ws.cell(row=row_num, column=5, value=crb['Subject API Group'])
            ws.cell(row=row_num, column=6, value=crb['RoleRef Kind'])
            ws.cell(row=row_num, column=7, value=crb['RoleRef Name'])
            ws.cell(row=row_num, column=8, value=crb['RoleRef API Group'])
            row_num += 1
        
        # Auto-adjust column widths
        for col in range(1, 9):
            max_length = 0
            column = get_column_letter(col)
            for cell in ws[column]:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column].width = adjusted_width
    
    def _create_namespace_scoped_sheet(self, wb):
        """Create NamespaceScoped sheet with Roles and RoleBindings"""
        ws = wb.create_sheet("NamespaceScoped")
        
        # Header styling
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        # Section 1: Roles
        ws['A1'] = 'ROLES'
        ws['A1'].font = Font(bold=True, size=14, color="FFFFFF")
        ws['A1'].fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
        ws.merge_cells('A1:F1')
        
        # Role headers
        role_headers = ['Role Name', 'Namespace', 'API Group', 'Resource', 'Verbs', 'Resource Names']
        for col_num, header in enumerate(role_headers, 1):
            cell = ws.cell(row=2, column=col_num)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Role data
        row_num = 3
        for role in self.roles:
            ws.cell(row=row_num, column=1, value=role['Role Name'])
            ws.cell(row=row_num, column=2, value=role['Namespace'])
            ws.cell(row=row_num, column=3, value=role['API Group'])
            ws.cell(row=row_num, column=4, value=role['Resource'])
            ws.cell(row=row_num, column=5, value=role['Verbs'])
            ws.cell(row=row_num, column=6, value=role['Resource Names'])
            
            # Highlight wildcards in red
            if '*' in role['Resource'] or '*' in role['Verbs']:
                for col in range(1, 7):
                    ws.cell(row=row_num, column=col).fill = PatternFill(
                        start_color="FFC7CE", end_color="FFC7CE", fill_type="solid"
                    )
            
            row_num += 1
        
        # Add spacing
        row_num += 2
        
        # Section 2: RoleBindings
        ws.cell(row=row_num, column=1, value='ROLEBINDINGS')
        ws.cell(row=row_num, column=1).font = Font(bold=True, size=14, color="FFFFFF")
        ws.cell(row=row_num, column=1).fill = PatternFill(start_color="70AD47", end_color="70AD47", fill_type="solid")
        ws.merge_cells(f'A{row_num}:I{row_num}')
        row_num += 1
        
        # RoleBinding headers
        rb_headers = [
            'RoleBinding Name', 'Namespace', 'Subject Kind', 'Subject Name', 'Subject Namespace',
            'Subject API Group', 'RoleRef Kind', 'RoleRef Name', 'RoleRef API Group'
        ]
        for col_num, header in enumerate(rb_headers, 1):
            cell = ws.cell(row=row_num, column=col_num)
            cell.value = header
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        row_num += 1
        
        # RoleBinding data
        for rb in self.role_bindings:
            ws.cell(row=row_num, column=1, value=rb['RoleBinding Name'])
            ws.cell(row=row_num, column=2, value=rb['Namespace'])
            ws.cell(row=row_num, column=3, value=rb['Subject Kind'])
            ws.cell(row=row_num, column=4, value=rb['Subject Name'])
            ws.cell(row=row_num, column=5, value=rb['Subject Namespace'])
            ws.cell(row=row_num, column=6, value=rb['Subject API Group'])
            ws.cell(row=row_num, column=7, value=rb['RoleRef Kind'])
            ws.cell(row=row_num, column=8, value=rb['RoleRef Name'])
            ws.cell(row=row_num, column=9, value=rb['RoleRef API Group'])
            row_num += 1
        
        # Auto-adjust column widths
        for col in range(1, 10):
            max_length = 0
            column = get_column_letter(col)
            for cell in ws[column]:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column].width = adjusted_width

if __name__ == '__main__':
    if len(sys.argv) != 3:
        print("Usage: rbac_analyzer.py <organized_dir> <reports_dir>")
        sys.exit(1)
    
    organized_dir = sys.argv[1]
    reports_dir = sys.argv[2]
    
    analyzer = RBACAnalyzer(organized_dir, reports_dir)
    analyzer.analyze_all()

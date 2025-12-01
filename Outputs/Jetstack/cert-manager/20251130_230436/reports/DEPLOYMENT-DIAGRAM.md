# Deployment Architecture Diagram

## Mermaid Diagram

```mermaid
graph TB

    subgraph cert-manager-system["🏢 Namespace: cert-manager-system"]
        cert-manager-system_deploy_cert_manager_cainjector["📦 Deployment<br/>cert-manager-cainjector<br/>Replicas: 1"]
        cert-manager-system_deploy_cert_manager_webhook["📦 Deployment<br/>cert-manager-webhook<br/>Replicas: 1"]
        cert-manager-system_deploy_cert_manager["📦 Deployment<br/>cert-manager<br/>Replicas: 1"]
        cert-manager-system_svc_cert_manager_cainjector["🌐 Service<br/>cert-manager-cainjector<br/>Type: ClusterIP<br/>Ports: 9402"]
        cert-manager-system_svc_cert_manager_webhook["🌐 Service<br/>cert-manager-webhook<br/>Type: ClusterIP<br/>Ports: 443, 9402"]
        cert-manager-system_svc_cert_manager["🌐 Service<br/>cert-manager<br/>Type: ClusterIP<br/>Ports: 9402"]
        cert-manager-system_sa_cert_manager_cainjector["👤 ServiceAccount<br/>cert-manager-cainjector"]
        cert-manager-system_sa_cert_manager_startupapicheck["👤 ServiceAccount<br/>cert-manager-startupapicheck"]
        cert-manager-system_sa_cert_manager_webhook["👤 ServiceAccount<br/>cert-manager-webhook"]
        cert-manager-system_sa_cert_manager["👤 ServiceAccount<br/>cert-manager"]
        cert-manager-system_job_cert_manager_startupapicheck["⚙️ Job<br/>cert-manager-startupapicheck"]
        cert-manager-system_role_cert_manager_startupapicheck_create_cert["🔒 Role<br/>cert-manager-startupapicheck:create-cert"]
        cert-manager-system_role_cert_manager_tokenrequest["🔒 Role<br/>cert-manager-tokenrequest"]
        cert-manager-system_role_cert_manager_webhook_dynamic_serving["🔒 Role<br/>cert-manager-webhook:dynamic-serving"]
    end

    subgraph kube-system["🏢 Namespace: kube-system"]
        kube-system_role_cert_manager_cainjector_leaderelection["🔒 Role<br/>cert-manager-cainjector:leaderelection"]
        kube-system_role_cert_manager_leaderelection["🔒 Role<br/>cert-manager:leaderelection"]
    end

    subgraph cluster_wide["🌍 Cluster-Wide Resources"]
        cluster_webhook_cert_manager_webhook["🔗 ValidatingWebhookConfiguration<br/>cert-manager-webhook"]
    end

    %% Connections
    cert-manager-system_deploy_cert_manager_cainjector -->|uses| cert-manager-system_sa_cert_manager_cainjector
    cert-manager-system_deploy_cert_manager_webhook -->|uses| cert-manager-system_sa_cert_manager_webhook
    cert-manager-system_deploy_cert_manager -->|uses| cert-manager-system_sa_cert_manager
    cluster_webhook_cert_manager_webhook -.->|calls| cert-manager-system_svc_cert_manager_webhook
    cert-manager-system_job_cert_manager_startupapicheck -->|uses| cert-manager-system_sa_cert_manager_startupapicheck

```

## RBAC Connections

```mermaid
graph LR

    sa_cert_manager_cainjector_cert_manager_system["👤 SA: cert-manager-cainjector<br/>NS: cert-manager-system"]
    role_cert_manager_cainjector["🔐 ClusterRole<br/>cert-manager-cainjector"]
    sa_cert_manager_cainjector_cert_manager_system -->|bound via<br/>cert-manager-cainjector| role_cert_manager_cainjector
    sa_cert_manager_cert_manager_system["👤 SA: cert-manager<br/>NS: cert-manager-system"]
    role_cert_manager_controller_approve:cert_manager_io["🔐 ClusterRole<br/>cert-manager-controller-approve:cert-manager-io"]
    sa_cert_manager_cert_manager_system -->|bound via<br/>cert-manager-controller-approve:cert-manager-io| role_cert_manager_controller_approve:cert_manager_io
    role_cert_manager_controller_certificates["🔐 ClusterRole<br/>cert-manager-controller-certificates"]
    sa_cert_manager_cert_manager_system -->|bound via<br/>cert-manager-controller-certificates| role_cert_manager_controller_certificates
    role_cert_manager_controller_certificatesigningrequests["🔐 ClusterRole<br/>cert-manager-controller-certificatesigningrequests"]
    sa_cert_manager_cert_manager_system -->|bound via<br/>cert-manager-controller-certificatesigningrequests| role_cert_manager_controller_certificatesigningrequests
    role_cert_manager_controller_challenges["🔐 ClusterRole<br/>cert-manager-controller-challenges"]
    sa_cert_manager_cert_manager_system -->|bound via<br/>cert-manager-controller-challenges| role_cert_manager_controller_challenges
    role_cert_manager_controller_clusterissuers["🔐 ClusterRole<br/>cert-manager-controller-clusterissuers"]
    sa_cert_manager_cert_manager_system -->|bound via<br/>cert-manager-controller-clusterissuers| role_cert_manager_controller_clusterissuers
    role_cert_manager_controller_ingress_shim["🔐 ClusterRole<br/>cert-manager-controller-ingress-shim"]
    sa_cert_manager_cert_manager_system -->|bound via<br/>cert-manager-controller-ingress-shim| role_cert_manager_controller_ingress_shim
    role_cert_manager_controller_issuers["🔐 ClusterRole<br/>cert-manager-controller-issuers"]
    sa_cert_manager_cert_manager_system -->|bound via<br/>cert-manager-controller-issuers| role_cert_manager_controller_issuers
    role_cert_manager_controller_orders["🔐 ClusterRole<br/>cert-manager-controller-orders"]
    sa_cert_manager_cert_manager_system -->|bound via<br/>cert-manager-controller-orders| role_cert_manager_controller_orders
    sa_cert_manager_webhook_cert_manager_system["👤 SA: cert-manager-webhook<br/>NS: cert-manager-system"]
    role_cert_manager_webhook:subjectaccessreviews["🔐 ClusterRole<br/>cert-manager-webhook:subjectaccessreviews"]
    sa_cert_manager_webhook_cert_manager_system -->|bound via<br/>cert-manager-webhook:subjectaccessreviews| role_cert_manager_webhook:subjectaccessreviews
    sa_cert_manager_startupapicheck_cert_manager_system["👤 SA: cert-manager-startupapicheck<br/>NS: cert-manager-system"]
    role_cert_manager_startupapicheck:create_cert["🔒 Role<br/>cert-manager-startupapicheck:create-cert<br/>NS: cert-manager-system"]
    sa_cert_manager_startupapicheck_cert_manager_system -->|bound via<br/>cert-manager-startupapicheck:create-cert| role_cert_manager_startupapicheck:create_cert
    role_cert_manager_tokenrequest["🔒 Role<br/>cert-manager-tokenrequest<br/>NS: cert-manager-system"]
    sa_cert_manager_cert_manager_system -->|bound via<br/>cert-manager-tokenrequest| role_cert_manager_tokenrequest
    role_cert_manager_webhook:dynamic_serving["🔒 Role<br/>cert-manager-webhook:dynamic-serving<br/>NS: cert-manager-system"]
    sa_cert_manager_webhook_cert_manager_system -->|bound via<br/>cert-manager-webhook:dynamic-serving| role_cert_manager_webhook:dynamic_serving
    role_cert_manager_cainjector:leaderelection["🔒 Role<br/>cert-manager-cainjector:leaderelection<br/>NS: kube-system"]
    sa_cert_manager_cainjector_cert_manager_system -->|bound via<br/>cert-manager-cainjector:leaderelection| role_cert_manager_cainjector:leaderelection
    role_cert_manager:leaderelection["🔒 Role<br/>cert-manager:leaderelection<br/>NS: kube-system"]
    sa_cert_manager_cert_manager_system -->|bound via<br/>cert-manager:leaderelection| role_cert_manager:leaderelection

```


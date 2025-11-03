# Kubernetes Observability Stack - Helm Umbrella Chart

A production-ready Helm umbrella chart for deploying a complete observability stack on AWS EKS, including Prometheus, Grafana, Loki, Tempo, and Alertmanager with enterprise-grade features like high availability, IRSA (IAM Roles for Service Accounts), S3 object storage, resource governance, and multi-environment support.

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Components](#components)
- [Features](#features)
- [Configuration](#configuration)
- [Deployment](#deployment)
- [Environment-Specific Settings](#environment-specific-settings)
- [Template Files](#template-files)
- [CI/CD](#cicd)
- [Maintenance](#maintenance)
- [Troubleshooting](#troubleshooting)

## 🎯 Overview

This project provides a unified Helm chart that manages all observability components as subcharts, ensuring consistency, version control, and modularity across environments (dev, staging, prod). The stack follows the **umbrella chart pattern**, where a parent chart declares dependencies on multiple subcharts and manages their configuration centrally.

### Key Benefits

- **Single deployment**: Install the entire observability stack with one Helm command
- **Environment overlays**: Separate configurations for dev, staging, and production
- **Production-ready**: HA configurations, resource governance, persistent storage
- **AWS-native**: IRSA integration, S3 object storage, EKS nodegroup targeting
- **GitOps-friendly**: CI/CD validation, structured configuration

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Umbrella Chart                            │
│  (helm/umbrella-chart/)                                     │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Prometheus   │  │   Grafana    │  │    Loki      │      │
│  │ (kube-prom   │  │  (standalone) │  │  (singleBin) │      │
│  │ -stack)      │  │              │  │              │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐                         │
│  │    Tempo     │  │ Alertmanager │                         │
│  │  (tracing)   │  │  (via kube-  │                         │
│  │              │  │   prom-stack)│                         │
│  └──────────────┘  └──────────────┘                         │
│                                                               │
└─────────────────────────────────────────────────────────────┘
```

### Component Relationships

- **Prometheus**: Metrics collection and storage (via `kube-prometheus-stack`)
- **Alertmanager**: Alert routing and notification (managed by `kube-prometheus-stack`)
- **Grafana**: Visualization and dashboards (standalone subchart)
- **Loki**: Log aggregation (single binary mode)
- **Tempo**: Distributed tracing backend

All components are pre-configured with datasources in Grafana, and Prometheus rules are provisioned via templates.

## 📁 Project Structure

```
SRE-LAB/
├── helm/
│   └── umbrella-chart/
│       ├── Chart.yaml              # Chart metadata and dependencies
│       ├── values.yaml              # Base configuration
│       ├── values-dev.yaml          # Development overlay
│       ├── values-staging.yaml      # Staging overlay
│       ├── values-prod.yaml         # Production overlay
│       └── templates/
│           ├── grafana-dashboards-configmap.yaml
│           ├── prometheus-rules.yaml
│           └── external-secrets.yaml
├── docs/
│   ├── README.md                    # This file
│   ├── context.md                    # Project context and AI collaboration rules
│   ├── changelog.yaml               # AI operational logbook
│   └── ai-log-append.py             # Changelog helper script
├── .github/
│   └── workflows/
│       └── helm-ci.yaml             # CI/CD pipeline
└── Makefile                         # Make targets for common operations
```

## 🔧 Components

### 1. Prometheus (kube-prometheus-stack)

**Chart**: `kube-prometheus-stack` v62.3.0  
**Purpose**: Metrics collection, storage, and alerting

**Key Features**:
- Prometheus operator-managed deployment
- Alertmanager integration (included in the stack)
- Persistent volume for metrics storage
- ServiceMonitor and PrometheusRule support
- IRSA-ready service account

**Configuration Path**: `kube-prometheus-stack.prometheus.prometheusSpec`

**Base Settings**:
- Replicas: 1
- Retention: 15 days
- Resources: 200m CPU / 512Mi memory (requests), 1 CPU / 2Gi (limits)
- Storage: 50Gi PVC (ReadWriteOnce)

### 2. Grafana (Standalone)

**Chart**: `grafana` v8.6.2  
**Purpose**: Dashboards and visualization

**Key Features**:
- Pre-configured datasources (Prometheus, Loki, Tempo)
- Sidecar dashboard provisioning (ConfigMap-based)
- External Secrets integration for admin credentials
- Nodegroup selection support

**Configuration Path**: `grafana.*`

**Base Settings**:
- Replicas: 1
- Resources: 100m CPU / 128Mi memory (requests), 500m CPU / 256Mi (limits)
- Service: ClusterIP
- Sidecar dashboards: Enabled (label: `grafana_dashboard`)

**Pre-configured Datasources**:
- `Prometheus`: `http://prometheus-kube-prometheus-prometheus:9090`
- `Loki`: `http://loki:3100`
- `Tempo`: `http://tempo:3100`

### 3. Loki (Single Binary)

**Chart**: `loki` v6.6.3  
**Purpose**: Log aggregation

**Key Features**:
- Single binary mode (simplified deployment)
- Filesystem or S3 storage (environment-dependent)
- Persistent volume support (when using filesystem)
- IRSA-ready service account

**Configuration Path**: `loki.*`

**Base Settings**:
- Replicas: 1
- Resources: 200m CPU / 512Mi memory (requests), 1 CPU / 2Gi (limits)
- Storage: Filesystem (dev) or S3 (staging/prod)
- Persistence: 50Gi PVC (when using filesystem)

### 4. Tempo

**Chart**: `tempo` v1.9.1  
**Purpose**: Distributed tracing

**Key Features**:
- Local or S3 storage backend
- Persistent volume support (when using local storage)
- IRSA-ready service account

**Configuration Path**: `tempo.*`

**Base Settings**:
- Replicas: 1
- Resources: 200m CPU / 512Mi memory (requests), 1 CPU / 2Gi (limits)
- Storage: Local (dev) or S3 (staging/prod)
- Persistence: 50Gi PVC (when using local storage)

### 5. Alertmanager

**Managed by**: `kube-prometheus-stack`  
**Purpose**: Alert routing and notification

**Configuration Path**: `kube-prometheus-stack.alertmanager.config`

**Base Configuration**:
- Route: Blackhole receiver (default)
- Grouping: By `job`
- Group wait: 30s
- Group interval: 5m
- Repeat interval: 3h

> **Note**: The standalone Alertmanager subchart is removed; Alertmanager is managed via the kube-prometheus-stack chart for better integration.

## ✨ Features

### 1. High Availability (HA)

**Pod Anti-Affinity**:
- Prevents co-location of replicas on the same node
- Uses `preferredDuringSchedulingIgnoredDuringExecution` (soft constraint)
- Enabled in staging/prod overlays
- Topology key: `kubernetes.io/hostname`

**Topology Spread Constraints**:
- Distributes pods evenly across availability zones
- `maxSkew: 1` ensures balanced distribution
- `ScheduleAnyway` allows scheduling even if perfect balance isn't possible
- Topology key: `topology.kubernetes.io/zone`

**Example** (from `values-staging.yaml`):
```yaml
affinity:
  podAntiAffinity:
    preferredDuringSchedulingIgnoredDuringExecution:
      - weight: 100
        podAffinityTerm:
          labelSelector:
            matchExpressions:
              - key: app
                operator: In
                values:
                  - grafana
          topologyKey: kubernetes.io/hostname
topologySpreadConstraints:
  - maxSkew: 1
    topologyKey: topology.kubernetes.io/zone
    whenUnsatisfiable: ScheduleAnyway
    labelSelector:
      matchLabels:
        app: grafana
```

### 2. IRSA (IAM Roles for Service Accounts)

Enables AWS IAM role assumption by Kubernetes service accounts without embedding credentials.

**Implementation**:
- Service account annotations with IAM role ARN
- Placeholders in base `values.yaml` (empty annotations)
- Environment-specific role ARNs in overlays

**Example** (from `values-prod.yaml`):
```yaml
kube-prometheus-stack:
  prometheus:
    prometheusSpec:
      serviceAccount:
        annotations:
          eks.amazonaws.com/role-arn: arn:aws:iam::ACCOUNT_ID:role/observability-prometheus-prod
```

**Required IAM Roles** (per environment):
- `observability-prometheus-{env}`
- `observability-loki-{env}`
- `observability-tempo-{env}`

**Prerequisites**:
- EKS cluster with OIDC provider enabled
- IAM roles with trust policies allowing the service account
- S3 bucket policies allowing access from the roles

### 3. S3 Object Storage

**Loki**:
- S3 buckets for chunks and ruler storage
- Requires IRSA or External Secrets for credentials
- Configurable via `loki.loki.storage.s3`

**Tempo**:
- S3 bucket for trace storage
- Configurable via `tempo.tempo.storage.trace.s3`

**Example** (from `values-staging.yaml`):
```yaml
loki:
  loki:
    storage:
      type: s3
      bucketNames:
        chunks: observability-loki-chunks-staging
        ruler: observability-loki-ruler-staging
      s3:
        endpoint: s3.us-east-1.amazonaws.com
        region: us-east-1
        secretAccessKey: ""  # Use IRSA or External Secrets
        accessKeyId: ""      # Use IRSA or External Secrets
```

**Note**: When using IRSA, `secretAccessKey` and `accessKeyId` can remain empty.

### 4. Resource Governance

**Resource Requests and Limits**:

| Environment | Component | CPU Requests | Memory Requests | CPU Limits | Memory Limits |
|------------|-----------|--------------|-----------------|------------|---------------|
| **Dev** | All | 100-200m | 128-512Mi | 500m-1 | 256Mi-2Gi |
| **Staging** | All | 500m | 1Gi | 2 | 4Gi |
| **Prod** | All | 1 | 2Gi | 4 | 8Gi |

**Persistent Volumes**:

| Component | Dev | Staging | Prod |
|-----------|-----|---------|------|
| Prometheus | 50Gi | 200Gi | 500Gi |
| Loki | 50Gi (filesystem) | Disabled (S3) | Disabled (S3) |
| Tempo | 50Gi (local) | Disabled (S3) | Disabled (S3) |

### 5. Nodegroup Selection

Enables targeting specific EKS nodegroups for pod placement.

**Configuration**:
- `nodeSelector`: Selects nodes by label
- `tolerations`: Allows scheduling on tainted nodes

**Example** (from `values-prod.yaml`):
```yaml
nodeSelector:
  eks.amazonaws.com/nodegroup: observability-prod
tolerations:
  - key: dedicated
    operator: Equal
    value: observability
    effect: NoSchedule
```

**Customization**:
- Update `nodeSelector` with your nodegroup label
- Adjust `tolerations` to match your node taints
- Remove tolerations if nodes are not tainted

### 6. External Secrets Integration

**Purpose**: Manage credentials securely without embedding secrets in values files

**Components**:
- Grafana admin credentials
- S3 object storage credentials (if not using IRSA)

**Configuration Path**: `externalSecrets.*`

**Example** (from `values.yaml`):
```yaml
externalSecrets:
  enabled: false  # Enable in production
  grafanaAdmin:
    secretStoreRef: "aws-secrets-manager"
    targetSecretName: grafana-admin
    data:
      - secretKey: admin-user
        remoteRef: { key: "grafana/admin/user" }
      - secretKey: admin-password
        remoteRef: { key: "grafana/admin/password" }
```

**Prerequisites**:
- External Secrets Operator installed in cluster
- ClusterSecretStore configured (e.g., AWS Secrets Manager)

## ⚙️ Configuration

### Base Values (`values.yaml`)

Contains shared configuration across all environments:
- Component defaults (replicas, resources, storage)
- Global labels and namespace
- Provisioning toggles
- External Secrets placeholders

### Environment Overlays

**Development** (`values-dev.yaml`):
- Minimal resources
- Filesystem/local storage
- Single replica
- No HA constraints

**Staging** (`values-staging.yaml`):
- Medium resources (500m CPU / 1Gi memory)
- S3 storage
- 2 replicas per component
- HA podAntiAffinity and topologySpreadConstraints
- Nodegroup targeting: `observability-staging`
- 200Gi Prometheus storage

**Production** (`values-prod.yaml`):
- High resources (1 CPU / 2Gi memory)
- S3 storage
- 3 replicas per component
- HA podAntiAffinity and topologySpreadConstraints
- Nodegroup targeting: `observability-prod`
- 500Gi Prometheus storage

### Configuration Merging

Helm merges values files in order:
1. Base `values.yaml`
2. Environment overlay (e.g., `values-prod.yaml`)

Overlays override base values, enabling environment-specific customization while maintaining a common base.

## 🚀 Deployment

### Prerequisites

1. **Kubernetes Cluster**: AWS EKS cluster with kubectl configured
2. **Helm**: v3.14.4 or later
3. **AWS Prerequisites** (for production):
   - EKS OIDC provider enabled
   - IAM roles for IRSA
   - S3 buckets for Loki/Tempo (if using S3)
   - External Secrets Operator (if using External Secrets)

### Quick Start

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd SRE-LAB
   ```

2. **Update chart dependencies**:
   ```bash
   make deps
   # or
   helm dependency update helm/umbrella-chart
   ```

3. **Render templates** (dry-run):
   ```bash
   make render ENV=dev
   # or
   helm template observability helm/umbrella-chart \
     -n observability \
     -f helm/umbrella-chart/values.yaml \
     -f helm/umbrella-chart/values-dev.yaml
   ```

4. **Install**:
   ```bash
   make install ENV=dev NAMESPACE=observability
   # or
   helm upgrade --install observability helm/umbrella-chart \
     -n observability \
     --create-namespace \
     -f helm/umbrella-chart/values.yaml \
     -f helm/umbrella-chart/values-dev.yaml
   ```

5. **Verify**:
   ```bash
   kubectl get pods -n observability
   kubectl get svc -n observability
   ```

### Make Targets

| Target | Description |
|--------|-------------|
| `make deps` | Update Helm chart dependencies |
| `make lint` | Lint the Helm chart |
| `make render ENV=dev` | Render templates for specified environment |
| `make install ENV=dev NAMESPACE=observability` | Install/upgrade the chart |
| `make uninstall NAMESPACE=observability` | Uninstall the chart |

### Custom Installation

Override values at install time:
```bash
helm upgrade --install observability helm/umbrella-chart \
  -n observability \
  --create-namespace \
  -f helm/umbrella-chart/values.yaml \
  -f helm/umbrella-chart/values-prod.yaml \
  --set grafana.replicas=5 \
  --set kube-prometheus-stack.prometheus.prometheusSpec.retention=60d
```

## 📊 Environment-Specific Settings

### Development

**Purpose**: Local development and testing

**Configuration**:
- Single replica per component
- Minimal resources (100-200m CPU, 128-512Mi memory)
- Filesystem/local storage (no S3 required)
- No HA constraints
- No nodegroup targeting
- 7-day Prometheus retention

**Use Case**: Development, local testing, CI/CD smoke tests

### Staging

**Purpose**: Pre-production validation

**Configuration**:
- 2 replicas per component
- Medium resources (500m CPU, 1Gi memory)
- S3 storage (IRSA required)
- HA podAntiAffinity and topologySpreadConstraints
- Nodegroup: `observability-staging`
- 15-day Prometheus retention
- 200Gi Prometheus storage

**Use Case**: Integration testing, performance validation, pre-production checks

### Production

**Purpose**: Production workloads

**Configuration**:
- 3 replicas per component
- High resources (1 CPU, 2Gi memory)
- S3 storage (IRSA required)
- HA podAntiAffinity and topologySpreadConstraints
- Nodegroup: `observability-prod`
- 30-day Prometheus retention
- 500Gi Prometheus storage

**Use Case**: Production monitoring, high availability, long-term metrics retention

## 📝 Template Files

### 1. Grafana Dashboards ConfigMap

**File**: `templates/grafana-dashboards-configmap.yaml`

**Purpose**: Provision Grafana dashboards via ConfigMaps

**How it works**:
- Creates a ConfigMap with dashboard JSON
- Labeled with `grafana_dashboard: "1"`
- Grafana sidecar automatically discovers and loads dashboards

**Toggle**: `provisioning.grafanaDashboards.enabled`

**Example Dashboard**:
- `overview.json`: Basic HTTP requests rate panel

**Adding Dashboards**:
1. Export dashboard JSON from Grafana UI
2. Add to ConfigMap `data` section
3. Reload Grafana or restart pods

### 2. Prometheus Rules

**File**: `templates/prometheus-rules.yaml`

**Purpose**: Define Prometheus recording rules and alerts

**How it works**:
- Creates a `PrometheusRule` CRD
- Prometheus operator automatically loads rules
- Rules are grouped by domain (e.g., `service-latency`)

**Toggle**: `provisioning.prometheusRules.enabled`

**Example Rules**:
- Recording rule: `job:http_request_duration_seconds:rate5m`
- Alert: `HighErrorRate` (5xx error rate > 5% for 10 minutes)

**Adding Rules**:
1. Add rule groups to `spec.groups`
2. Follow Prometheus rule format
3. Use severity labels: `warning`, `critical`, `info`

### 3. External Secrets

**File**: `templates/external-secrets.yaml`

**Purpose**: Manage secrets via External Secrets Operator

**How it works**:
- Creates `ExternalSecret` CRDs
- External Secrets Operator syncs from external stores (e.g., AWS Secrets Manager)
- Creates Kubernetes secrets for consumption

**Toggle**: `externalSecrets.enabled`

**Secrets Managed**:
- `grafana-admin`: Grafana admin credentials
- `observability-object-storage`: S3 credentials (if not using IRSA)

**Prerequisites**:
- External Secrets Operator installed
- ClusterSecretStore configured
- Update `secretStoreRef` in values

## 🔄 CI/CD

### GitHub Actions Workflow

**File**: `.github/workflows/helm-ci.yaml`

**Triggers**:
- Pull requests
- Pushes to `main` or `master`

**Jobs**:
1. **Matrix Strategy**: Tests all environments (dev, staging, prod)
2. **Steps**:
   - Checkout code
   - Setup Helm v3.14.4
   - Update dependencies
   - Lint chart
   - Template validation (dry-run)

**Output**: Validates that all environment configurations are syntactically correct and can be templated.

### Local Validation

```bash
# Lint
make lint

# Template validation
make render ENV=dev
make render ENV=staging
make render ENV=prod
```

## 🔧 Maintenance

### Updating Chart Dependencies

```bash
# Update dependencies
make deps

# Check for updates
helm dependency list helm/umbrella-chart

# Update specific chart
helm dependency update helm/umbrella-chart
```

### Upgrading the Stack

```bash
# Dry-run upgrade
helm upgrade --install observability helm/umbrella-chart \
  -n observability \
  -f helm/umbrella-chart/values.yaml \
  -f helm/umbrella-chart/values-prod.yaml \
  --dry-run

# Perform upgrade
helm upgrade --install observability helm/umbrella-chart \
  -n observability \
  -f helm/umbrella-chart/values.yaml \
  -f helm/umbrella-chart/values-prod.yaml
```

### Rollback

```bash
# List releases
helm list -n observability

# Rollback to previous version
helm rollback observability -n observability

# Rollback to specific revision
helm rollback observability 2 -n observability
```

### Scaling

Update replicas in environment overlay:
```yaml
# values-prod.yaml
grafana:
  replicas: 5
```

Or override at install:
```bash
helm upgrade --install observability helm/umbrella-chart \
  -n observability \
  -f helm/umbrella-chart/values.yaml \
  -f helm/umbrella-chart/values-prod.yaml \
  --set grafana.replicas=5
```

### Backup and Restore

**Prometheus Data**:
- Backed up via persistent volume snapshots
- Restore from snapshot to PVC

**Loki/Tempo Data** (S3):
- S3 versioning enabled (recommended)
- Cross-region replication (optional)
- Lifecycle policies for cost optimization

**Grafana Dashboards**:
- Exported as JSON (backed up in Git via templates)
- Restored via ConfigMap updates

## 🐛 Troubleshooting

### Pods Not Starting

**Check pod status**:
```bash
kubectl get pods -n observability
kubectl describe pod <pod-name> -n observability
kubectl logs <pod-name> -n observability
```

**Common issues**:
- **Image pull errors**: Check image pull secrets
- **Resource constraints**: Verify node resources
- **NodeSelector**: Ensure nodes match selector labels
- **Tolerations**: Verify pods can tolerate node taints

### Persistent Volume Issues

**Check PVC status**:
```bash
kubectl get pvc -n observability
kubectl describe pvc <pvc-name> -n observability
```

**Common issues**:
- **StorageClass not found**: Create or update StorageClass
- **Insufficient storage**: Resize PVC or provision larger storage

### IRSA Not Working

**Verify service account annotation**:
```bash
kubectl get sa <service-account-name> -n observability -o yaml
```

**Check IAM role trust policy**:
- Verify OIDC provider URL matches
- Ensure service account namespace matches

**Test IRSA**:
```bash
# Exec into pod
kubectl exec -it <pod-name> -n observability -- sh

# Test AWS credentials (if AWS CLI installed)
aws sts get-caller-identity
```

### S3 Access Issues

**Check IRSA**:
- Verify service account has IAM role annotation
- Check IAM role has S3 permissions

**Check External Secrets** (if using):
```bash
kubectl get externalsecret -n observability
kubectl describe externalsecret <secret-name> -n observability
```

**Verify S3 bucket policy**:
- Ensure bucket allows access from IAM role
- Check bucket name and region match configuration

### Grafana Not Accessible

**Check service**:
```bash
kubectl get svc -n observability
```

**Port forward** (for local access):
```bash
kubectl port-forward svc/grafana 3000:80 -n observability
```

**Access Grafana**:
- URL: `http://localhost:3000`
- Default credentials: Check External Secrets or values

### Prometheus Not Scraping

**Check ServiceMonitor**:
```bash
kubectl get servicemonitor -n observability
```

**Check Prometheus targets**:
- Access Prometheus UI: `kubectl port-forward svc/prometheus-kube-prometheus-prometheus 9090:9090 -n observability`
- Navigate to Status → Targets

## 📚 Additional Resources

- [Prometheus Documentation](https://prometheus.io/docs/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Loki Documentation](https://grafana.com/docs/loki/)
- [Tempo Documentation](https://grafana.com/docs/tempo/)
- [Helm Documentation](https://helm.sh/docs/)
- [AWS IRSA Documentation](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html)

## 🤝 Contributing

See `docs/context.md` for project context and AI collaboration rules.

## 📄 License

[Add your license here]

---

**Last Updated**: 2025-11-03  
**Chart Version**: 0.1.0  
**Maintained by**: [Your Team/Organization]


# Project Context – Kubernetes Observability Stack (Helm-based)

## 🧭 Goal
The goal of this project is to build a **Helm-based Kubernetes observability stack** for AWS environments. This stack will deploy and manage Prometheus, Grafana, Loki, Tempo, and Alertmanager — providing metrics, logs, traces, and alerts within a unified and automated setup.

The Helm solution must follow **one clearly defined deployment approach**, based on the **umbrella chart** model. This architecture enables managing all observability components as subcharts, ensuring consistency, version control, and modularity across environments.

## ⚙️ Scope
- **Platform:** Kubernetes (AWS EKS)
- **Deployment tool:** Helm (umbrella chart pattern)
- **IaC tooling:** Terraform, Ansible, Docker, Helm
- **Monitoring stack:** Prometheus, Grafana, Loki, Tempo, Alertmanager

## 🧩 Data Structure
The project is organized into clear layers and directories for maintainability and collaboration between human developers and AI assistants.

### 1. Infrastructure Layer
- **terraform/** → Terraform configurations for AWS (EKS, networking, IAM, etc.)
- **ansible/** → Optional automation playbooks for pre/post-deployment steps (e.g., node prep, log agent install)

### 2. Application Layer
- **helm/**
  - **umbrella-chart/** (main chart)
    - `Chart.yaml` → Defines dependencies for Prometheus, Grafana, Loki, Tempo, Alertmanager
    - `values.yaml` → Centralized configuration for all subcharts
    - `charts/` → Folder containing subcharts (as dependencies or local references)

### 3. Observability Stack
- Prometheus → Metrics collection
- Grafana → Dashboards and visualization
- Loki → Log aggregation
- Tempo → Tracing
- Alertmanager → Alerts and notifications

### 4. Documentation Layer
- **docs/**
  - `context.md` → This file
  - `changelog.yaml` → The AI operational logbook
  - `architecture-diagram.png` → High-level system overview diagram

## 🧠 AI Collaboration Rules
1. The AI agent must act as a **computer engineer**, never condescending or simplifying concepts unnecessarily.
2. The agent must **always explain** what it plans to do **before executing or generating** any code, configuration, or structure — and **wait for confirmation**.
3. The agent must maintain a **changelog** (`changelog.yaml`) to track every modification, phase, and micro-decision. This changelog serves as a **logbook for AI continuity** — optimized for machine parsing, not human reading.
4. Each modification to the project must be followed by a changelog update with precise metadata.

### Changelog Maintenance

1. **Purpose:** The changelog is the **AI’s logbook**, tracking all atomic tasks, failures, known bad paths, and the current phase. It is **machine-first**, not designed for human readability.  
2. **Location:** `docs/changelog.yaml`  
3. **Initial state:** The changelog **can be pre-created** with an initial entry (`project:init`) or the AI can create it in its first run. Either approach is fine; the key is that the AI must know where it left off.  
4. **Update process:**  
   - The AI **reads the changelog** at session start to reconstruct `state.current` and `history`.  
   - Before executing any task, it checks for identical previous entries to avoid repetition.  
   - After performing an atomic task (once confirmed by the human), it **runs the `ai-log-append.py` helper script** to append the task safely:
     - Adds a UTC timestamp
     - Ensures append-only behavior
     - Maintains structured JSON/YAML for machine parsing
5. **Atomic task rules:**  
   - Each task gets a unique `atomic_task_id`  
   - Failed paths are marked in `known_bad_paths`  
   - Retries limited to 3, then escalate for human input

> **Key point:** The AI **never writes directly to the changelog**; it must use the helper script to avoid corruption and ensure every entry is consistent.

## ✅ Recommended Enhancements and Operating Practices

- **Environment overlays**: Maintain a base `values.yaml` and per-environment overlays (`values-dev.yaml`, `values-staging.yaml`, `values-prod.yaml`). Provide `helmfile` or Make targets to select environments consistently.
- **Pin and mirror dependencies**: Lock subchart versions in `Chart.yaml` and mirror OCI artifacts to a trusted registry (e.g., ECR or `ghcr.io`) to avoid upstream drift.
- **Stateful backends**: Define S3 buckets and IAM for Loki/Tempo object storage, configure retention and compactor, and enable rulers (where applicable) with durable storage.
- **Security and IAM**: Use IRSA for Prometheus, Loki, Tempo, and Grafana; restrict service accounts and apply `NetworkPolicy` to limit scrape and ingress paths.
- **Secrets management**: Integrate External Secrets Operator for credentials (Grafana admin, datasources, Alertmanager receivers). Avoid embedding secrets in `values` files.
- **Dashboards and datasources as code**: Provision Grafana via sidecar/ConfigMaps with curated dashboards; pre-wire Prometheus, Loki, and Tempo datasources.
- **Alerts as code**: Keep PrometheusRule groups and Alertmanager config versioned in-repo, organized by domain with clear severity labels and routes.
- **SLOs and recording rules**: Include latency/error-rate histograms, recording rules, and SLO burn alerts to reduce noise and standardize reliability measures.
- **Resource governance**: Set `requests/limits`, `podAntiAffinity`, `topologySpreadConstraints`, and appropriate persistent volumes per component.
- **CI/CD for charts**: Add chart linting (chart-testing), `helm lint`, `helm template` diffs, and a kind-based smoke install. Auto-publish the umbrella chart to an OCI registry.
- **Operator runbook**: Document ports, log levels, common failure modes, upgrade steps, and backup/restore for stateful components.
- **Changelog helper details**: Use the helper script to append to `docs/changelog.yaml` with UTC timestamps, YAML/JSON-structured entries, and simple file locking to avoid races. Prefer timezone-aware UTC and consider `Z` suffix for easier parsing.
- **Rollback strategy**: Define `helm rollback` procedures and snapshot/backup steps for object storage before schema or retention changes.

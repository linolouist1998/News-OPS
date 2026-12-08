# News OPS — AI-Powered News Delivery Platform

News OPS is a containerized news delivery platform that collects articles from RSS feeds, generates AI-powered summaries using Google Gemini, and delivers personalized email digests through Brevo. The application is deployed on Kubernetes using a dedicated PostgreSQL database and scheduled batch workloads.

## Key Features

- Automated news collection from BBC and The Guardian.
- AI-powered news summarization and on-demand email delivery.
- Web-based subscription registration with administrator approval.
- Daily news delivery scheduled for 8:00 AM IST using Kubernetes CronJobs.
- Persistent subscriber and delivery history management.
- Application health checks and duplicate scheduled delivery protection.

## Technology Stack

| Category | Technologies |
| --- | --- |
| Backend | Python 3.12, FastAPI |
| Database | PostgreSQL 16 |
| Containerization | Docker, Docker Compose |
| Orchestration | Kubernetes, Kind |
| AI & Email | Google Gemini, Brevo |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    U["User / Browser"] --> PF["Local port forwarding"]
    PF --> S["ClusterIP Service"]
    S --> A["FastAPI Deployment"]

    C["CronJob - 8 AM IST"] --> J["Job"]
    J --> W["Worker Pod"]

    A --> H["Headless Service"]
    W --> H
    H --> DB[("PostgreSQL StatefulSet")]
    DB --> PVC["PersistentVolumeClaim"]
    PVC --> PV["PersistentVolume"]

    A --> RSS["RSS News Sources"]
    A --> AI["Google Gemini"]
    A --> B["Brevo Email Delivery"]
    W --> RSS
    W --> AI
    W --> B

    CM["ConfigMap"] -.-> A
    CM -.-> W
    SE["Secret"] -.-> A
    SE -.-> W
```

The web application and scheduled worker share the same Docker image. Configuration and credentials are injected through Kubernetes ConfigMaps and Secrets.

## Kubernetes Implementation

| Resource | Purpose |
| --- | --- |
| Deployment & ReplicaSet | Web application lifecycle management |
| StatefulSet | PostgreSQL workload management |
| ClusterIP & Headless Services | Internal connectivity and service discovery |
| PV, PVC & StorageClass | Persistent database storage and provisioning |
| ConfigMap & Secret | Configuration and credential management |
| Job & CronJob | On-demand and scheduled news delivery |
| Liveness & Readiness Probes | Health-based workload management |
| Resource Requests & Limits | CPU and memory management |

## Project Structure

```text
News-OPS/
├── app/
├── db/
├── Dockerfile
├── compose.yaml
├── config.yaml
├── deployment.yaml
├── statefulset.yaml
├── postgres-service.yaml
├── service.yaml
├── pvc.yaml
├── cronjob.yaml
├── requirements.txt
└── README.md
```

## Engineering Highlights

- Deployed and tested the application on a local Kind Kubernetes cluster.
- Verified database persistence across Pod deletion and recreation.
- Implemented Kubernetes-native configuration, health probes and resource management.
- Diagnosed and resolved workload configuration and database connectivity issues.
- Validated the complete workflow through a manual Kubernetes Job and successful email receipt.



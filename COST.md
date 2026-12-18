# COST.md · what this deployment would cost on Azure

> **DRAFT.** Before submitting, check each price in the Azure pricing calculator
> (azure.microsoft.com → Pricing calculator) and update the **Checked** column.
> Region: **East US**, pay-as-you-go, USD, 730 hours per month, no reservations or savings plans.

## What we are pricing

The same setup that runs on minikube:

- **The app:** `churn-api`, 2 to 6 pods, each requesting 100m CPU and 256Mi and limited to 500m and 512Mi.
- **Platform:** Envoy Gateway, Argo CD and Prometheus + Grafana.
- **Traffic:** low. One public entry point, well under 1 GB of data a month.

## Option A: AKS with two small nodes

| Item | Choice | Unit price | Per month | Checked |
|---|---|---|---|---|
| Control plane | Free tier (no SLA) | $0 | $0.00 | ☐ |
| Nodes | 2 × Standard_B2s (2 vCPU, 4 GiB), Linux | ≈ $0.0416 / hour each | ≈ $60.74 | ☐ |
| Node OS disks | 2 × 128 GiB Premium SSD (P10), the AKS default | ≈ $19.71 each | ≈ $39.42 | ☐ |
| Load balancer | Standard, up to 5 rules | $0.025 / hour + $0.005 / GB | ≈ $18.25 | ☐ |
| Public IP | 1 Standard static IPv4 | ≈ $0.005 / hour | ≈ $3.65 | ☐ |
| Monitoring | Prometheus + Grafana in the cluster (uses node capacity); Azure Monitor managed Prometheus for a small metric volume | ≈ $0.16 per 10M samples ingested | ≈ $3.00 | ☐ |
| **Total** | | | **≈ $125** | |

**Notes**

- **If you need an SLA:** the Standard tier adds **$0.10 per cluster per hour (≈ $73)**, bringing the total to **≈ $198 per month**.
- **Memory is tight:** two B2s nodes give 8 GiB in total. That is just enough for the app, Argo CD, Envoy Gateway and kube-prometheus-stack. With `Standard_B2ms` (8 GiB each, ≈ $0.083 per hour), the nodes alone cost ≈ $121.
- **Smaller disks save money:** 30 GiB Standard SSD disks would bring the disk line down to about $5.
- **The cost is fixed:** you pay it even if nobody calls `/predict`.

## Option B: Azure Container Apps, scaled to zero

The same image runs as one container app with 0.5 vCPU and 1 GiB, scaling from 0 up to 6 replicas.

| Item | Unit price | Free grant per month | Per month | Checked |
|---|---|---|---|---|
| vCPU (active) | ≈ $0.000024 per vCPU-second | 180,000 vCPU-seconds | see the scenarios below | ☐ |
| Memory (active) | ≈ $0.000003 per GiB-second | 360,000 GiB-seconds | see the scenarios below | ☐ |
| Requests | ≈ $0.40 per million | 2 million | $0.00 | ☐ |
| Environment, ingress, load balancer | included in the Consumption plan | | $0.00 | ☐ |

| Scenario | Usage | Per month |
|---|---|---|
| **Scaled to zero, about 2 busy hours a day** (60 hours a month) | 108,000 vCPU-seconds and 216,000 GiB-seconds, both inside the free grant | **≈ $0** |
| **Always on, minimum of 1 replica** | (1,296,000 − 180,000) × $0.000024 + (2,592,000 − 360,000) × $0.000003 | **≈ $34** (less once idle replicas get the lower idle rate) |

Container Apps has its own built-in metrics in Azure Monitor. Adding managed Prometheus and Grafana would cost about the same small amount as in Option A.

## Comparison

| | AKS (Option A) | Container Apps (Option B) |
|---|---|---|
| Monthly cost at low traffic | ≈ $125 (≈ $198 with an SLA) | ≈ $0 to $34 |
| Cost when idle | Full price | $0 when scaled to zero |
| Control | Full Kubernetes: Argo CD, Gateway API, HPA, PrometheusRule, everything in this lab | Managed; no kubectl, Argo CD or custom controllers |
| Cold start | None | A few seconds after scaling from zero |

## When each one wins

**Container Apps wins** for a single model API with spiky or low traffic. It costs almost nothing when idle, and nobody has to run the platform.

**AKS wins** once you run many services, or once you need full Kubernetes: GitOps with Argo CD, custom autoscaling, service meshes, GPUs, or strict network control. At that point the fixed node cost is shared across many workloads.

**At steady, high traffic** the per-second Container Apps bill grows past the cost of a few reserved AKS nodes, so AKS (with reservations) becomes cheaper as well as more flexible.

## Sources

- Azure pricing calculator: https://azure.microsoft.com/en-us/pricing/calculator/
- AKS pricing (Free and Standard tiers): https://azure.microsoft.com/en-us/pricing/details/kubernetes-service/
- Load Balancer pricing: https://azure.microsoft.com/en-us/pricing/details/load-balancer/
- Container Apps pricing and free grant: https://azure.microsoft.com/en-us/pricing/details/container-apps/ and https://learn.microsoft.com/en-us/azure/container-apps/billing

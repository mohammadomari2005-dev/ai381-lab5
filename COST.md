# COST.md · what this deployment would cost on Azure

> Prices checked on 1 January 2027 against the Azure Retail Prices API (prices.azure.com), which serves the
> same list prices as the pricing calculator. Region: **East US**, pay-as-you-go, USD, 730 hours per month,
> no reservations or savings plans.

## What we are pricing

The same setup that runs on minikube:

- **The app:** `churn-api`, 2 to 6 pods, each requesting 100m CPU and 256Mi and limited to 500m and 512Mi.
- **Platform:** Envoy Gateway, Argo CD and Prometheus + Grafana.
- **Traffic:** low. One public entry point, well under 1 GB of data a month.

## Option A: AKS with two small nodes

| Item | Choice | Unit price | Per month | Checked |
|---|---|---|---|---|
| Control plane | Free tier (no SLA) | $0 | $0.00 | ☑ |
| Nodes | 2 × Standard_B2s (2 vCPU, 4 GiB), Linux | $0.0416 / hour each | $60.74 | ☑ |
| Node OS disks | 2 × 128 GiB Premium SSD (P10), the AKS default | $19.71 / month each | $39.42 | ☑ |
| Load balancer | Standard, up to 5 rules | $0.025 / hour + $0.005 / GB | $18.25 | ☑ |
| Public IP | 1 Standard static IPv4 | $0.005 / hour | $3.65 | ☑ |
| Monitoring | Prometheus + Grafana in the cluster (uses node capacity); Azure Monitor managed Prometheus for a small metric volume | $0.16 per 10M samples ingested | ≈ $3.00 (assumes about 1,000 series every 15 s, ≈ 175M samples a month) | ☑ |
| **Total** | | | **≈ $125** | |

**Notes**

- **If you need an SLA:** the Standard tier adds **$0.10 per cluster per hour ($73)**, bringing the total to **≈ $198 per month**.
- **Memory is tight:** two B2s nodes give 8 GiB in total. That is just enough for the app, Argo CD, Envoy Gateway and kube-prometheus-stack. With `Standard_B2ms` (8 GiB each, $0.0832 per hour), the nodes alone cost $121.47.
- **Smaller disks save money:** 32 GiB Standard SSD disks (E4, $2.40 per month each) would bring the disk line down to $4.80.
- **The cost is fixed:** you pay it even if nobody calls `/predict`.

## Option B: Azure Container Apps, scaled to zero

The same image runs as one container app with 0.5 vCPU and 1 GiB, scaling from 0 up to 6 replicas.

| Item | Unit price | Free grant per month | Per month | Checked |
|---|---|---|---|---|
| vCPU (active) | $0.000024 per vCPU-second (idle: $0.000003) | 180,000 vCPU-seconds | see the scenarios below | ☑ |
| Memory (active) | $0.000003 per GiB-second (idle: the same) | 360,000 GiB-seconds | see the scenarios below | ☑ |
| Requests | $0.40 per million | 2 million | $0.00 | ☑ |
| Environment, ingress, load balancer | included in a Consumption-only environment | | $0.00 | ☑ |

| Scenario | Usage | Per month |
|---|---|---|
| **Scaled to zero, about 2 busy hours a day** (60 hours a month) | 108,000 vCPU-seconds and 216,000 GiB-seconds, both inside the free grant | **≈ $0** |
| **Always on, minimum of 1 replica** | (1,296,000 − 180,000) × $0.000024 + (2,592,000 − 360,000) × $0.000003 | **≈ $33.48** (less when the replica is idle: idle vCPU costs $0.000003 instead of $0.000024) |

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
- Azure Retail Prices API (the numbers above): https://prices.azure.com/api/retail/prices
- AKS pricing (Free and Standard tiers): https://azure.microsoft.com/en-us/pricing/details/kubernetes-service/
- Load Balancer pricing: https://azure.microsoft.com/en-us/pricing/details/load-balancer/
- Container Apps pricing and free grant: https://azure.microsoft.com/en-us/pricing/details/container-apps/ and https://learn.microsoft.com/en-us/azure/container-apps/billing

---

# Lab 6: what the LLM costs

Measured on 25 December 2026 with `python -m llm.benchmark` (8 requests per level, up to 128 tokens each).
The cloud-size rows use the image built by the `llm-image` workflow: `ghcr.io/mohammadomari2005-dev/ai381-lab5-llm:7a32684`.

| Where | Model | Concurrency | TTFT median (s) | TTFT worst (s) | Tokens/s (all requests) | Cost while running | $ per 1M generated tokens |
|---|---|---|---|---|---|---|---|
| Laptop, GPU (RTX 5060 Ti, 16 GB) | qwen3:4b-instruct | 1 | 0.02 | 0.04 | 122.9 | electricity only | not priced |
| Laptop, GPU (RTX 5060 Ti, 16 GB) | qwen3:4b-instruct | 4 | 0.06 | 0.10 | 309.2 | electricity only | not priced |
| Cloud size, 2 vCPU / 4 GiB (container on the laptop, Option B) | qwen2.5:3b | 1 | 0.19 | 0.21 | 7.3 | $0.216 per hour | **8.23** |
| Cloud size, 2 vCPU / 4 GiB (container on the laptop, Option B) | qwen2.5:3b | 4 | 15.99 | 16.08 | 12.6 | $0.216 per hour | **4.77** |

- **Price used:** Azure Container Apps, Consumption plan, active rate: (2 vCPU × $0.000024 + 4 GiB × $0.000003) × 3600 s =
  **$0.216 per hour**. The free monthly grant is not subtracted.
- **Formula:** price per hour ÷ (tokens per second × 3600) × 1,000,000. Example: 0.216 ÷ (12.6 × 3600) × 1,000,000 ≈ $4.8.
- **The two rows are not a pure hardware comparison:** the laptop runs a different model on a GPU. A cloud vCPU may also be
  slower than one of this laptop's cores.
- **Concurrency on CPU:** four requests at once make each token cheaper ($4.77 instead of $8.23), but the server works on only
  two at a time (`OLLAMA_NUM_PARALLEL=2`), so the others wait: the median time to first token rises from 0.19 s to 15.99 s.

## Cold start

With the image already on disk, the server answered `/v1/models` after 2.0 s, and the first real answer took another 7.3 s
while the model loaded into memory. Scale to zero costs nothing while idle, but the first request waits for the cold start;
in a real cloud the platform may also have to pull the image (about 5 GB compressed), which these numbers do not include.

## When is a hosted API cheaper?

A hosted API is cheaper at any traffic this server can handle: OpenRouter is listed with a larger Qwen model (Qwen3 8B) at about $0.12 per 1M
input and $0.46 per 1M output tokens, about 10 times less than our best case of $4.77, and we only reach $4.77 when the
server is busy every second. Kept on all month, this server costs about $158 (0.216 × 730 h) whether or not anyone uses it.
Running our own makes sense for other reasons: data that must not leave our infrastructure, a fixed model version, or a GPU
that is kept busy.

Source for the hosted price: https://llmapipricing.com/qwen-api-pricing/ (OpenRouter listing; other sites show different prices,
so check the provider's page before quoting it).

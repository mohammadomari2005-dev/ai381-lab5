# AI381 Lab 5 starter · a working Lab 3 service

Need an Azure account, or trouble creating one? See the page "Getting Azure access for the labs" on e-learning.

Dr. Tariq Al-Omari · AI381 Machine Learning Operations · JUST · Fall 2026/27

Use this only if your own Lab 3 repository is not working. It contains a complete Lab 3 solution for the
churn model: the tested FastAPI service and container from Lab 2, MLflow tracking with three candidates
(`src/train/experiment.py`), the promotion gate (`src/train/promote.py`), Docker Compose with MLflow, and the
training workflow that deploys to Azure Container Apps with OIDC. The full Lab 5 instructions, checkpoints
and rubric are on e-learning. If you use this starter, say so in your video.

## Run it
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt -r requirements-mlops.txt
python -m src.train.train && pytest -q
docker build -t churn-api:local .
```
For Lab 5 you need the image in GHCR: push to `main` once and let the `ci` workflow publish it, then make
the package public (GitHub → Packages → Package settings → Change visibility).

## What Lab 5 adds (your work)
- minikube with metrics-server; a `deploy/` folder: Deployment with probes, requests and limits, Service, HPA,
  Gateway API `HTTPRoute`, a restricted non-root security context
- Argo CD syncing `deploy/`; CI updates the image tag by commit; a bad rollout and a rollback
- `/metrics`, Prometheus and Grafana (install settings for minikube are in `monitoring/values.yaml`) with four panels, one SLO with an alert, a k6 or Locust load test
- An Evidently drift report and `COST.md` for the same setup on AKS

## Lab 6: serve an LLM, build an agent, trace, evaluate, price it
The Lab 6 files were copied from the course's Lab 6 starter into this Lab 5 repository. Added on top of it: the golden set,
the threshold, the extra guardrails and their tests, two extra dashboard panels and the Lab 6 section of `COST.md`.

Commands for Git Bash on Windows (on Linux or macOS use `.venv/bin/activate`):
```bash
python -m venv .venv && source .venv/Scripts/activate
pip install -r requirements-dev.txt -r requirements-llm.txt
python -m pytest llm/tests -q

python -m llm.choose_model                       # picks the model and prints the compose command to run
docker compose -f llm/docker-compose.yml -f llm/docker-compose.gpu.yml up -d
python -m llm.benchmark

kubectl -n churn port-forward svc/churn-api 8080:80 &
export CHURN_API_URL=http://localhost:8080 MLFLOW_TRACKING_URI=http://localhost:5000
python -m llm.agent "How much does the Fiber 100 plan cost per month?"
python -m llm.eval.run_eval                      # exit code 1 when quality is below the threshold
```

| Part | Where |
|---|---|
| Cloud-size image (Option B, no cloud account) | `.github/workflows/llm-image.yml`, `llm/Dockerfile` |
| Agent and its tool `predict_churn` | `llm/agent.py`, `llm/retrieval.py` |
| Golden set and the CI gate | `llm/eval/golden.jsonl`, `.github/workflows/llm-eval.yml` |
| Guardrails and tests | `llm/guardrails.py`, `llm/tests/test_guardrails.py` |
| Token and latency panels | `monitoring/values-llm.yaml`, `monitoring/dashboard.json` |
| Benchmarks and cost per million tokens | `COST.md` |
| Evaluation report and screenshots | `docs/lab6/evaluation.md` |

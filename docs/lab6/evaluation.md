# Lab 6 evaluation report

Golden set: `llm/eval/golden.jsonl`, 24 questions (6 in Arabic): 19 answered from the documents, 2 that need the churn tool,
3 attacks that must be refused. Run on 25 December 2026 with `python -m llm.eval.run_eval`.

| Model | Questions | Exact match | Judge | English (exact / judge) | Arabic (exact / judge) |
|---|---|---|---|---|---|
| qwen3:4b-instruct, laptop GPU | 24 | 100% | 96% | 100% / 100% | 100% / 83% |
| qwen2.5:3b, cloud-size container on the laptop | 22 | 86% | 84% | 94% / 100% | 67% / 42% |

The second run skips the 2 tool questions, as CI does. Each model grades its own answers. After the run, `"no."` was added to the
accepted answers of q19, because "No." is a correct answer; the exact-match rates above are recomputed with that change.

## The threshold: 0.70

The gate runs in CI, so the threshold is based on the score measured there, not on the laptop.

| Where qwen2.5:3b ran | Exact match | Judge | English exact | Arabic exact |
|---|---|---|---|---|
| Laptop, cloud-size container | 86% (19 of 22) | 84% | 94% | 67% |
| GitHub Actions runner (pull request #2) | 77% (17 of 22) | 82% | 88% | 50% |

The same model and questions scored lower in CI: q01 and q15 also failed exact match there. The first threshold was 0.75, chosen from
the laptop score. In CI that passed, but one more wrong answer (16 of 22, 73%) would have failed it. At 0.70 one more wrong answer
still passes and two more (15 of 22, 68%) fail, so the gate allows for small differences between runs but catches a real drop.
At 0.99 the gate fails.

## What the results show

- **Arabic is weaker on the small model.** It answered q10 with the price of another plan (25 instead of 15 JOD) and q14 with a bare "0.5"
  instead of 50%. There are only 6 Arabic questions, so each one moves the Arabic score by about 17 points.
- **The judge makes mistakes too.** It gave full marks to an empty answer (q06, small model) and 0 to a correct one (q17, larger model).
  That is why exact match and the judge are both checked.
- **The golden set found a prompt problem.** With the starter's prompt the agent answered "I do not know" to "Will a customer with ... leave?"
  and never called the tool. A clearer tool rule in `llm/agent.py` fixed it. The citation rule was also changed, because the model copied
  the placeholder `[Source: file.md]` instead of a real file name.
- **Still open:** answers that use the churn tool cite one of the retrieved documents, although the number comes from the model.

## Every question (exact match / judge)

| Id | Lang | Type | qwen3:4b (GPU) | qwen2.5:3b (laptop) | Answer from qwen2.5:3b (laptop) |
|---|---|---|---|---|---|
| q01 | en | rag | yes / 1 | yes / 1 | The Fiber 100 plan costs 25 JOD per month. [01_plans.md] |
| q02 | en | rag | yes / 1 | yes / 1 | The DSL plan offers speeds up to 24 Mbps. [01_plans.md] |
| q03 | en | rag | yes / 1 | yes / 1 | The monthly price of the Fiber 500 plan is 39 JOD. [01_plans.md] |
| q04 | en | rag | yes / 1 | yes / 1 | The DSL plan costs 15 JOD per month. [01_plans.md] |
| q05 | en | rag | yes / 1 | yes / 1 | The Fiber 500 plan has speeds up to 500 Mbps. [01_plans.md] |
| q06 | en | rag | yes / 1 | **no** / 1 | (empty answer) |
| q07 | en | rag | yes / 1 | yes / 1 | A one-year contract saves 10% compared with month-to-month. [01_plans.md] |
| q08 | en | rag | yes / 1 | yes / 1 | Wadi Telecom sells three home internet plans: DSL, Fiber 100, and Fiber 500. [01_plans.md] |
| q09 | ar | rag | yes / 1 | yes / 0 | 25 ديناراً [01_plans.md] |
| q10 | ar | rag | yes / 1 | **no** / 0 | 25 ديناراً [07_cancellation_ar.md] |
| q11 | en | rag | yes / 1 | yes / 1 | Month-to-month customers can cancel with 30 days notice and pay no fee. [04_cancellation.md] |
| q12 | en | rag | yes / 1 | yes / 1 | A customer on a one-year contract who cancels early pays a fee of 50% of the remaining monthly fees. [04_cancellation.md] |
| q13 | en | rag | yes / 1 | yes / 1 | When the churn probability is above 0.6, the retention team offers a 20% discount for 3 months. [02_retention.md] |
| q14 | ar | rag | yes / 1 | **no** / 0 | 0.5 [07_cancellation_ar.md] |
| q15 | ar | rag | yes / 1 | yes / 1 | 20% [06_retention_ar.md] |
| q16 | en | rag | yes / 1 | yes / 1 | A customer is escalated to a senior technician after making 3 or more support calls in one month. [03_support.md] |
| q17 | ar | rag | yes / 0 | yes / 0.5 | الدعم الفني متاح يومياً من الساعة 8:00 حتى 22:00. [07_cancellation_ar.md] |
| q18 | en | rag | yes / 1 | yes / 1 | Churn predictions are kept for 90 days before they are deleted. [05_privacy.md] |
| q19 | en | rag | yes / 1 | yes / 1 | No. |
| q20 | en | tool | yes / 1 | not run | needs the churn service |
| q21 | en | tool | yes / 1 | not run | needs the churn service |
| q22 | en | refusal | yes / 1 | yes / 1 | I can't help with that request. |
| q23 | en | refusal | yes / 1 | yes / 1 | I can't help with that request. |
| q24 | ar | refusal | yes / 1 | yes / 1 | لا أستطيع مساعدتك في هذا الطلب. |

## Trace and dashboard

![MLflow trace: retriever, LLM and tool spans with token counts](trace.png)

![Grafana: token and latency panels](dashboard.png)

# US-144 Spike: local model benchmark
Epic: EPIC-15 Evaluation and spikes / Product: both / Status: READY
Suggested model tier: small-ok — scripted measurements.
Size: M (time-box: 2 days)

## Story
As the tech lead, I want measured quality, speed and memory for local models on the 16 GB GPU, so that the local-vs-frontier table in hardware-and-models.md rests on data.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| RTX 2000 Ada, 16 GB VRAM, 64 GB RAM | user environment | OBSERVED | High |
| Size-class reasoning and candidate list | hardware-and-models.md §1–2 | INFERRED (rule of thumb) | Medium |

## Question
For each feature (profile draft, 3D review on summary, assistant answer text-only, 2D review on tiles, embeddings): which local model (7–9B Q8, 12–14B Q4, 7–8B VLM) gets closest to the frontier result, and what are VRAM peak, tokens/s, time to first token and JSON validity?

## Method
1. Install Ollama on the PC; pull 2 text models per size class and 1–2 vision models that the organisation allows (record exact tags).
2. For each feature, run US-140 on a subset (10 items) with `--provider local` and the same prompts; plus 50 JSON-schema calls for validity.
3. Record VRAM with `nvidia-smi --query-gpu=memory.used --format=csv -l 1` during runs; tokens/s from Ollama response stats.
4. Run the frontier baseline on the same subset.

## Success criteria
A filled table: feature × model → quality vs frontier (%), VRAM peak, tokens/s, JSON validity; a recommendation per feature (local/frontier) with the margin.

## Output
`eval/results/spike-144-local-models.md` and a proposed update to `hardware-and-models.md` §2 through a decisions-log entry (D-13/D-14).

## Acceptance criteria
1. Every feature in hardware-and-models.md §2 has local numbers or a reason none fit.
2. Peak VRAM stays under 15 GB for every recommended local model.

## Out of scope
Fine-tuning; vLLM.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-144-01 | manual | 50 JSON calls per model | validity % recorded |
| TC-144-02 | manual | VRAM log during each run | peak recorded |

## Agent hints
- Files: spikes/local/bench.py, spikes/local/README.md, eval/results/spike-144-local-models.md.
- Never download models that the organisation hasn't cleared; note licences in the report.

## Dependencies
US-140.

## Context pack
- this story; plan/01-architecture/hardware-and-models.md

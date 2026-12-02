# Hardware and AI models

**Machine:** one PC, NVIDIA RTX 2000 Ada (16 GB VRAM), 64 GB RAM. Frontier models through API keys in environment variables. Open-weight models can run locally.

## 1. What fits in 16 GB VRAM

Rule of thumb: weights ≈ parameters × bytes per weight, plus KV cache (about 1–3 GB at 8–16k context for 7–14B models), plus runtime overhead (about 0.5–1 GB). Keep about 1.5 GB of headroom for the desktop and display.

| Size class | Precision | Approx. weights | Fits 16 GB? | Notes |
|---|---|---|---|---|
| 3–4B text | Q8 / FP16 | 4–8 GB | Yes | fast; weak reasoning |
| 7–9B text | Q8 | 8–9 GB | Yes, with 8–16k context | good for drafting and short structured tasks |
| 12–14B text | Q4_K_M | 8–9 GB | Yes, with about 8k context | best local reasoning that fits |
| 24–32B text | Q4 | 15–20 GB | **No** (CPU offload is about 5–10× slower) | not planned |
| 7–8B vision-language | Q4–Q8 | 5–9 GB + image tokens | Yes, small images only | a full A1/A3 drawing at a readable resolution is thousands of image tokens |
| Embedding model (e.g. bge-m3, nomic-embed) | FP16 | 0.5–2.5 GB | Yes, alongside one LLM | can also run on CPU |
| OCR / layout models (PaddleOCR, docTR) | FP32 | < 1 GB | Yes | only if spike US-141 needs them |

Only **one** mid-size model should be resident at a time. The worker queue `gpu` runs with concurrency 1 (see `architecture.md`).

## 2. Decision per AI feature

Default provider settings come from environment variables. Never write keys into files.

```
LLM_PROVIDER=fake|frontier|local       # per-feature overrides below
LLM_FRONTIER_BASE_URL, LLM_FRONTIER_API_KEY, LLM_FRONTIER_MODEL, LLM_FRONTIER_VISION_MODEL
LLM_LOCAL_BASE_URL (Ollama, default http://localhost:11434), LLM_LOCAL_MODEL, LLM_LOCAL_EMBED_MODEL
AI_FEATURE_<NAME>_PROVIDER             # e.g. AI_FEATURE_PROFILE_DRAFT_PROVIDER=local
```

| Feature (story) | Choice | Why | Local candidate | What to measure to confirm |
|---|---|---|---|---|
| **2D drawing review** (US-071) | **Frontier vision model** | Needs reading of small text, tolerance symbols and GD&T on large sheets, plus engineering reasoning. The vendor uses a frontier model (P3 §2.3 `ai_model: "gpt"`; P1 §2.4). 7–8B local VLMs can't take full-sheet resolution in 16 GB. | 7–8B VLM on tiled crops (US-144) | Finding precision and recall on the evaluation set; localisation hit rate (finding within ±5 % of the labelled box); JSON validity; p50/p95 latency; cost per page |
| **Finding localisation** (US-071, US-073) | **Frontier**, optionally helped by local OCR text boxes (decided by spike US-141) | The vendor's server method is unknown (RP row 50). | PaddleOCR/docTR for snapping | Hit rate with and without OCR snapping |
| **Assistant follow-up answers** (US-076, US-106) | **Frontier** (text + the finding's crop image) | Short answers, but they need the same drawing understanding as the review. The vendor answers in about 6 s (P3 §2.4). | 12–14B Q4 text-only, from the finding text only | Human rating of 20 answers; latency |
| **Profile drafting wizard** (US-083) | **Frontier by default, local allowed** (`AI_FEATURE_PROFILE_DRAFT_PROVIDER`) | Small rewriting task with low volume; a 7–9B model is likely enough. | 7–9B Q8 | Side-by-side rating of 10 drafts; length limit (5000 characters) respected |
| **3D model review** (US-103) | **Frontier text model** over the geometry summary JSON | Input is structured text (US-102), not images. Reasoning quality matters most. | 12–14B Q4 (fits; about 8k context limits summary size) | Findings precision on 3D evaluation parts; face-reference validity (every cited face exists) |
| **Reference library retrieval** (US-085) | **Local embedding model** + pgvector (PROVISIONAL, OQ-07) | Reference PDFs stay on the PC; embeddings are cheap and fit beside an LLM, or run on CPU. | — | Retrieval recall@5 on 20 labelled questions |
| **Autodraft assumptions** (US-160, later) | **Frontier** | Complex multi-step reasoning; out of v1 unless spike S4 says go. | — | Spike criteria in US-160 |
| **Tests and CI** | **`fake` provider** | Deterministic, offline, free. | — | — |

## 3. Fallbacks

1. **Frontier API unavailable** (outage, quota): runs end in `failed` with a clear error (US-075). No silent switch to local, because quality differs. Users retry later.
2. **External APIs forbidden by policy** (OQ-04): set every feature to `local`. Expect much lower 2D review quality. Use tiled 7–8B VLM review (approach from US-144) and label results as "local model" in the UI. Re-run the evaluation before release.
3. **GPU busy or out of memory**: the `gpu` queue has concurrency 1. Jobs wait instead of loading a second model. An OOM error fails the job with a clear message.
4. **Cost control**: every AI call records model, tokens in and out, and duration on the run (US-060), and adds a usage event (US-061). The quota (US-062) can cap spend per team.

## 4. Data handling (to confirm with IT, OQ-04)

- Only the needed page images or geometry summary are sent to the frontier API, never the original CAD file.
- Use an organisation-approved endpoint (e.g. a company tenant with zero data retention).
- Log prompts and responses only in development (`AI_LOG_PROMPTS=false` by default).

## 5. Benchmark plan (US-144)

On the PC, with Ollama, for each candidate local model: peak VRAM (`nvidia-smi --query-gpu=memory.used --format=csv -l 1`), tokens/s, time to first token, JSON validity over 50 calls, and evaluation-set scores against the frontier result for the same input. Record results in `eval/results/`, and update this file's decision table through a decision-log entry.

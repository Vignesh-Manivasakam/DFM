# US-085 Use reference standards in AI reviews with clause citations
Epic: EPIC-09 Profiles and references / Product: both / Status: READY (D-29)
Suggested model tier: frontier-recommended — pgvector chunk indexing plus prompt grounding.
Size: M

## Story
As an engineer, I want automated reviews to retrieve relevant clauses from our attached company standard PDFs and cite the document, page, and quote inside findings, so that every rule check is traceable.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Run snapshot `reference_document_names` | EV drawing detail | OBSERVED | High |
| `reference_citation` on comments and replies (null in all captures) | EV comments query | OBSERVED (field only) | High |
| Citation shape and display | — | Internal schema designed for v1 | — |
| Retrieval approach (`text-embedding-3-large` + pgvector) | `D-29` (`OQ-07`); hardware-and-models.md | FINAL (PO) | High |

## Detailed requirements
- **Data (`profiles`):** `ReferenceChunk(id uuid, document FK ReferenceDocument, page int, chunk_index int, content text, embedding vector/JSONB)` (pgvector on Postgres per `D-29`; cosine-similarity fallback in Python/SQLite test DB). Update `ReferenceDocument.index_status` (`pending | running | completed | failed`).
- **Ingestion Job (`US-084` hook):** On PDF upload, enqueue `profiles.tasks.index_reference_document(doc_id)` on queue `cpu`: extract per-page text via `pypdfium2`, split into ≤800-char overlapping chunks, embed via `get_provider("reference_embed").embed(...)` (reads `settings.LLM_FRONTIER_EMBED_MODEL` defaulting to `"text-embedding-3-large"` per `D-29` / `US-008`, or `FakeProvider` in tests).
- **Retrieval & Prompting (`ai/handlers.py::drawing_review`):** When `run.review_profile` has attached `reference_documents`, embed the review query + profile instructions + extracted page text snippet, retrieve top 5 chunks, pass them into `drawing_review_user.md`, and extend `DRAWING_REVIEW_SCHEMA` with optional `citation: {"document_id": uuid, "document_name": str, "page": int, "quote": str}`.
- **Materialisation & UI:** Store validated `citation` inside `Comment.reference_citation`; drop fabricated or unattached `document_id`s before saving; render a clickable citation pill (`"<Document> · p.<page>"`) on the comment card that opens a read-only excerpt modal showing `quote`.

## Acceptance criteria
1. Uploading a 2-page PDF indexes chunks via the `reference_embed` provider and sets `index_status="completed"`.
2. Running a review with an attached reference document (fake provider) populates `Comment.reference_citation` and displays the citation pill.
3. Any citation referencing an unattached or unknown `document_id` is stripped before saving.

## Out of scope for first version
OCR of scanned image-only standard PDFs; automatic clause diffing across standard revisions.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-085-01 | integration | index 2-page fixture PDF (fake embedder) | chunks created, `index_status="completed"` |
| TC-085-02 | unit | cosine top-k retrieval over indexed chunks | returns top matching clause chunks |
| TC-085-03 | integration | review run with attached doc (fake) | `Comment.reference_citation` populated |
| TC-085-04 | unit | postprocess strips unknown `document_id` | citation set to `null` |
| TC-085-05 | component | comment card with citation | renders pill & opens quote excerpt modal |

## Agent hints
- Files: `backend/profiles/{models.py,tasks.py,retrieval.py}`, `backend/ai/{handlers.py,schemas.py,materialise.py,fixtures/drawing_review.json}`, `frontend/src/features/comments/CommentCard.tsx`.
- Verify: `cd backend && uv run pytest profiles ai -q`; `cd frontend && npm run test -- src/features/comments`.

## Dependencies
- Stories: US-084, US-071, US-008 (`LLM_FRONTIER_EMBED_MODEL` config).
- Decision: D-29.

## Context pack
- this story; `plan/04-open-questions/decisions-log.md` (`D-29`); `US-084`, `US-071`

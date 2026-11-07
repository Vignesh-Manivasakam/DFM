# US-085 Use reference documents in reviews with citations
Epic: EPIC-09 Profiles and references / Product: both / Status: BLOCKED-BY-DATA (G5)
Suggested model tier: frontier-recommended — retrieval plus citation formatting.
Size: M

## Story
As an engineer, I want reviews to check my drawing against our standards and cite the relevant clause, so that findings are traceable to company rules.

## Evidence
| Requirement | Source | Basis | Confidence |
|---|---|---|---|
| Run snapshot `reference_document_names` | EV drawing detail | OBSERVED | High |
| `reference_citation` on comments and replies (null in all captures) | EV comments query | OBSERVED (field only) | High |
| Citation shape and display | — | Unknown | — |
| Retrieval approach (local embeddings + pgvector) | OQ-07; hardware-and-models.md | PROVISIONAL | — |

## What is missing
A non-null `reference_citation` example and how it appears in the UI; whether the whole document or excerpts are sent.

## Capture steps (product owner, manual; docs/replica-plan.md §5.0)
1. In the vendor Reference library, upload a short test standard PDF you wrote (e.g. a 2-page "Company drawing rules" with numbered clauses such as "4.2 All holes need a depth callout").
2. Attach it to a review profile (Review profiles → edit → references). Screenshot the editor.
3. Upload a test drawing that violates one clause; run a review with that profile. Save the HAR (`G05-reference-review.har`).
4. Copy the comment JSON of the finding that cites the clause (look for `reference_citation`) into `notes.md`.
5. Screenshot how the citation shows in the comment card; click it and screenshot what opens.
6. Ask the assistant in that thread about the clause and copy the AI reply JSON.

## Provisional requirements (do not build until captured)
- Index reference PDFs into page-level text chunks with local embeddings (`reference_embed` feature); retrieve top 5 chunks per review; ask the model to cite `{document, page, quote}`; store in `reference_citation`.

## Acceptance criteria
To be written after capture and OQ-07.

## Out of scope
OCR of scanned standards.

## Tests
| ID | Level | Input / steps | Expected |
|---|---|---|---|
| TC-085-01 | integration | review with a referenced doc | defined after capture |

## Agent hints
- BLOCKED-BY-DATA: stop and report.

## Dependencies
US-084, US-071; capture G5; OQ-07.

## Context pack
- this story; docs/replica-plan.md §5 (G5)

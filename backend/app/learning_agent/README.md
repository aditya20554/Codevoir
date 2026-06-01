# CodeVoir Learning Agent

A RAG-based (Retrieval-Augmented Generation) AI learning assistant for interview preparation. Upload any source material and ask questions, generate study content, or run mock interviews — all grounded in your own documents.

---

## How It Works

### Pipeline Overview

```
[Upload Source] → Extract Text → Chunk → Embed → Store
[Ask Question]  → Embed Query → Hybrid Search → LLM Prompt → Answer + Sources
```

### 1. Ingestion

Sources are loaded, cleaned, and split into 1200-character overlapping chunks (180-char overlap, splitting on paragraph/sentence boundaries). Each chunk is embedded using a deterministic local embedding function — no paid embedding API required.

**Embedding approach** (`services/embeddings.py`):
- Tokenizes text, hashes each token with SHA-256
- Maps tokens into a 384-dimensional vector
- Log-dampens repeated words to avoid term dominance
- L2-normalizes the final vector

### 2. Retrieval

When a question is asked, the engine runs **hybrid search** (`services/vector_store.py`):

```
final_score = (0.78 × cosine_similarity) + (0.22 × lexical_token_overlap)
```

Top 8 chunks are retrieved. Confidence is derived from the best chunk score:
- `>= 0.38` → high
- `>= 0.18` → medium
- `< 0.18`  → low

### 3. Generation

The LLM receives three context layers (`services/rag_engine.py`):

| Layer | Content |
|---|---|
| Retrieved chunks | Top 8 semantically similar source segments |
| Generated memory | Previously generated flashcards, flowcharts, notes (ranked by lexical overlap) |
| Source structure map | Document overview — pages, headings, file paths |

Answers are mode-aware:

| Mode | Behavior |
|---|---|
| `beginner` | Simple language, one analogy, one example |
| `intermediate` | Practical developer details |
| `advanced` | Internals, tradeoffs, edge cases |
| `interview` | Crisp definition + example + likely follow-up |
| `production` | Reliability, scaling, debugging focus |
| `hinglish` | Natural Hinglish with technical terms in English |

---

## Supported Source Types

| Type | Endpoint | Details |
|---|---|---|
| PDF | `POST /api/learning/sources/pdf` | Multipart file upload |
| URL | `POST /api/learning/sources/url` | Fetches and indexes a web page |
| GitHub repo | `POST /api/learning/sources/github` | Up to 80 files |
| Plain text | `POST /api/learning/sources/text` | Paste raw notes |

---

## API Endpoints

### Sources

```
GET    /api/learning/sources                      List all indexed sources
DELETE /api/learning/sources/{doc_id}             Remove a source
POST   /api/learning/sources/pdf                  Upload PDF
POST   /api/learning/sources/url                  Index a URL
POST   /api/learning/sources/github               Index a GitHub repo
POST   /api/learning/sources/text                 Index plain text
GET    /api/learning/export/markdown/{doc_id}     Export source summary as markdown
```

### Chat

```
POST /api/learning/chat
```

Request body:
```json
{
  "question": "What is React reconciliation?",
  "doc_ids": ["abc123"],
  "user_id": "local-user",
  "mode": "interview",
  "strict_sources": true,
  "generated_context": ""
}
```

Response:
```json
{
  "answer": "...",
  "sources": [...],
  "confidence": "high",
  "suggested_followups": [...]
}
```

### Generate Study Material

```
POST /api/learning/generate
```

`generation_type` options:

| Type | Output |
|---|---|
| `summary` | Structured study summary with interview section |
| `notes` | Concise revision notes |
| `cheatsheet` | Markdown table: Concept / Meaning / Example / Tip |
| `flashcards` | 5–8 active recall Q&A cards |
| `interview_questions` | Beginner → advanced questions with ideal answers |
| `revision_plan` | 3-day study plan |
| `flowchart` / `mindmap` | Expandable topic tree from the source |
| `project_pitch` | 60-second pitch + architecture walkthrough |
| `architecture_map` | Layered system diagram in markdown |
| `knowledge_graph` | Concept relationship map |
| `skill_gap_heatmap` | Scored skill gaps with priority fixes |
| `weak_answer_rewrite` | Rewrites a weak answer with score improvement |
| `source_mock_interview` | 6 source-grounded interview questions |
| `evidence_coverage_meter` | Coverage scores for a given answer |
| `answer_studio` | Before/after answer improvement |
| `first_impression_simulator` | What an evaluator sees in the first 10 seconds |
| `opportunity_kit` | Full application prep kit |
| `judge_demo_kit` | Hackathon judge demo script |
| `interview_replay_timeline` | Timestamped replay of an interview session |

### Other Endpoints

```
POST /api/learning/flowchart/expand           Expand a single flowchart node deeper
POST /api/learning/from-session/{session_id}  Generate revision plan from an interview session
POST /api/learning/mock-interview             Source-grounded mock interview (3–12 questions)
POST /api/learning/weak-answer                Rewrite and score a weak answer
POST /api/learning/prepare-opportunity        Job or hackathon opportunity prep kit
```

---

## File Structure

```
backend/app/learning_agent/
├── routes.py                   FastAPI router — all endpoints
├── schemas.py                  Pydantic request/response models
├── loaders/
│   ├── pdf_loader.py           Extract text from PDF pages
│   ├── url_loader.py           Fetch and parse web pages
│   └── github_loader.py        Fetch files from a GitHub repo
└── services/
    ├── chunker.py              Split text into overlapping chunks
    ├── embeddings.py           Local 384-dim deterministic embeddings
    ├── vector_store.py         Hybrid semantic + lexical search
    ├── source_store.py         Chunk and document persistence
    ├── rag_engine.py           Retrieval, prompt assembly, LLM call
    └── generator.py            Study material generation
```

---

## Key Design Decisions

**No external vector DB** — chunks and embeddings are stored locally via `source_store`. Zero infra dependencies; runs fully offline.

**Semantic embeddings with graceful fallback** — when an embedding-capable
provider is configured (OpenAI `text-embedding-3-small` or Gemini
`text-embedding-004`), `embed_with_model()` in `services/embeddings.py` produces
true semantic vectors; otherwise it falls back to a local SHA-256 + character
n-gram hash embedding that needs no API key. Each chunk stores the `embed_model`
it was indexed with, and queries are embedded in the same space, so mixed
corpora (older local-embedded docs + newer provider-embedded docs) score
correctly. Parsed chunks are cached in memory by file mtime, and overlapping
near-duplicate chunks are de-duplicated before being sent to the LLM.

**Generated outputs as second memory layer** — previously generated flashcards and flowcharts are fed back into the RAG context on future queries, so the agent builds on what it already produced for the user.

**Strict source mode** — with `strict_sources: true`, the LLM answers only from uploaded material and flags what is missing, rather than falling back to general knowledge.

**Centralized LLM gateway** — uses CodeVoir's existing `llm_service`, so Gemini / OpenAI / Groq / Anthropic fallback logic stays in one place and the learning agent inherits it automatically.

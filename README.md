# Insurance Assistant — Agentic AI Chatbot

> AI-powered insurance policy assistant with RAG pipeline, LangGraph agents,
> hybrid BM25 + FAISS retrieval, NLI hallucination detection, and a React frontend.

---

## Tech Stack

| Layer | Technology |
|---|---|
| LLM | Groq API — `llama-3.3-70b-versatile` (free) |
| Agent | LangGraph — multi-node stateful workflow |
| Retrieval | FAISS + BM25 hybrid with cross-encoder reranker |
| Safety | NLI entailment-based hallucination detection |
| Backend | FastAPI + asyncpg + psycopg2 |
| Database | PostgreSQL |
| Embeddings | `all-MiniLM-L6-v2` — runs locally, no API key |
| Frontend | React 18 + Vite + React Router |

---

## Project Structure

```
Insurance-Assistant/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app, all routes
│   │   ├── config.py                # Environment config
│   │   ├── database.py              # Async DB queries (asyncpg)
│   │   ├── database_sync.py         # Sync DB queries (psycopg2, for agent tools)
│   │   ├── agent/
│   │   │   ├── insurance_agent.py   # LangGraph graph + chat()
│   │   │   ├── agent_tools.py       # 5 LangChain tools
│   │   │   └── prompts.py           # System prompt
│   │   ├── retrieval/
│   │   │   ├── retrieval_engine.py  # BM25 + FAISS + RRF + reranker
│   │   │   └── chunker.py           # Semantic chunker
│   │   ├── safety/
│   │   │   └── hallucination_detector.py
│   │   └── models/
│   │       └── schemas.py           # Pydantic schemas
│   ├── scripts/
│   │   ├── seed_data.py             # Populate DB with sample data
│   │   └── build_index.py           # Build FAISS + BM25 index
│   ├── sql/
│   │   └── schema.sql               # All CREATE TABLE statements
│   ├── .env.example
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/insurance.js         # All API calls
│   │   ├── components/
│   │   │   ├── ChatWidget.jsx       # Floating AI chatbot (all pages)
│   │   │   ├── Navbar.jsx
│   │   │   └── Layout.jsx
│   │   └── pages/
│   │       ├── Home.jsx             # Landing page
│   │       ├── Policies.jsx         # Policy lookup
│   │       ├── Claims.jsx           # Claims tracker
│   │       └── RetrievalTest.jsx    # RAG retrieval tester
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
├── .gitignore
└── README.md
```

---

## Prerequisites

Make sure the following are installed before starting:

| Tool | Version | Download |
|---|---|---|
| Python | 3.10+ | https://python.org |
| Node.js | 18+ | https://nodejs.org |
| PostgreSQL | 14+ | https://postgresql.org |
| Git | Any | https://git-scm.com |

---

## Setup and Run — Step by Step

### Step 1 — Clone the repository

```bash
git clone https://github.com/kishor-gn14/Insurance-Assistant.git
cd Insurance-Assistant
```

### Step 2 — Get a free Groq API key

1. Go to [https://console.groq.com](https://console.groq.com)
2. Sign up (free, no credit card required)
3. Click **API Keys** → **Create API key**
4. Copy the key (starts with `gsk_...`)

---

### Backend Setup

#### Step 3 — Navigate to backend folder

```bash
cd backend
```

#### Step 4 — Create and activate virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python -m venv venv
source venv/bin/activate
```

#### Step 5 — Install Python dependencies

```bash
pip install fastapi "uvicorn[standard]" python-dotenv pydantic asyncpg psycopg2-binary sqlalchemy
pip install langchain langgraph langchain-community langchain-groq langchain-core groq
pip install faiss-cpu rank-bm25 numpy
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install sentence-transformers transformers
```

#### Step 6 — Configure environment variables

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Open `.env` and fill in your values:

```env
GROQ_API_KEY=gsk_your_actual_key_here
LLM_MODEL=llama-3.3-70b-versatile
DATABASE_URL=postgresql://postgres:YOUR_PG_PASSWORD@localhost:5432/insurance_bot
```

#### Step 7 — Create the PostgreSQL database

```bash
psql -U postgres -c "CREATE DATABASE insurance_bot;"
psql -U postgres -d insurance_bot -f sql/schema.sql
```

#### Step 8 — Seed the database with sample data

```bash
python scripts/seed_data.py
```

Expected output:
```
✅ Done — 15 policies, 10 claims, 28 documents
```

#### Step 9 — Build the FAISS + BM25 retrieval index

```bash
python scripts/build_index.py
```

> ⚠️ First run downloads HuggingFace models (~500 MB). Takes 2–5 minutes.

#### Step 10 — Start the backend server

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Verify it's running:
```bash
curl http://localhost:8000/health
```

Expected:
```json
{"status": "healthy", "service": "insurance-chatbot", "index_ready": true, "index_chunks": 95}
```

---

### Frontend Setup (new terminal)

#### Step 11 — Navigate to frontend folder

```bash
cd frontend
```

#### Step 12 — Install frontend dependencies

```bash
npm install
```

#### Step 13 — Start the frontend dev server

```bash
npm run dev
```

---

### Step 14 — Open in browser

| Service | URL |
|---|---|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |

---

## Run with Docker (alternative)

```bash
# Copy and fill in .env first
cp backend/.env.example backend/.env
# Edit backend/.env with your GROQ_API_KEY

# Start all services
docker-compose up --build

# Seed data (first time only)
docker-compose exec backend python scripts/seed_data.py
docker-compose exec backend python scripts/build_index.py
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/chat` | Main AI chat with session memory |
| `GET` | `/policies/{number}` | Get policy by policy number |
| `GET` | `/policies/{number}/claims` | Get claims for a policy |
| `GET` | `/policies/type/{type}` | Get policies by type |
| `POST` | `/retrieve` | Direct RAG retrieval test |
| `GET` | `/sessions/{id}/history` | Conversation history |
| `POST` | `/admin/rebuild-index` | Rebuild FAISS + BM25 index |
| `GET` | `/health` | Health check |

---

## AI Agent Tools

| Tool | Trigger | Description |
|---|---|---|
| `lookup_policy` | POL-XXXX-XXX | Policy details, coverage, premium, validity |
| `lookup_policy_by_name` | Holder name | Find all policies under a name |
| `check_claim_status` | CLM-XXXX-XXX or POL-XXXX-XXX | Claim status, approved amount, adjuster notes |
| `retrieve_policy_info` | Any insurance question | Coverage, exclusions, FAQs, procedures |
| `calculate_premium_estimate` | Policy type + coverage + age | Annual and monthly premium estimate |

---

## Insurance Domains Covered

| Domain | Topics |
|---|---|
| Health Insurance | Coverage, waiting periods, exclusions, cashless claims, NCB, riders, IRDAI regulations |
| Bike Insurance | Third-party, comprehensive, IDV, zero-dep, RSA, claim process, NCB |
| Car Insurance | Coverage, add-ons, NCB guide, zero-dep, claim process |
| Life Insurance | Term, endowment, ULIP, death claims, riders, underwriting, tax benefits |
| Home Insurance | Structure, contents, exclusions, claim process |
| Travel Insurance | Medical emergency abroad, trip cancellation, baggage loss |
| Business Insurance | Liability, professional indemnity, cyber, marine, fire |

---

## Sample Test Queries

```bash
# General insurance question — triggers RAG retrieval
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is covered under health insurance?", "session_id": "test-1"}'

# Policy lookup — triggers DB tool
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Show details for policy POL-2024-001", "session_id": "test-2"}'

# Follow-up — tests multi-turn memory (same session_id)
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Are there any claims on that policy?", "session_id": "test-2"}'

# Claim status lookup
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the status of claim CLM-2024-003?", "session_id": "test-3"}'

# Premium estimate — triggers calculate tool
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Estimate health insurance premium for 32 year old in Bangalore with 5 lakh coverage", "session_id": "test-4"}'

# Bike insurance question
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What does bike insurance cover?", "session_id": "test-5"}'

# Drug interaction
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "My bike was stolen. What should I do?", "session_id": "test-6"}'
```

---

## Environment Variables Reference

| Variable | Description | Example |
|---|---|---|
| `GROQ_API_KEY` | Free key from console.groq.com | `gsk_xxx...` |
| `LLM_MODEL` | Primary Groq model | `llama-3.3-70b-versatile` |
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:pw@localhost:5432/insurance_bot` |
| `EMBEDDING_MODEL` | Local HuggingFace embedding model | `all-MiniLM-L6-v2` |
| `RERANKER_MODEL` | Cross-encoder reranker | `cross-encoder/ms-marco-MiniLM-L-6-v2` |
| `NLI_MODEL` | NLI model for hallucination detection | `cross-encoder/nli-deberta-v3-small` |
| `HALLUCINATION_THRESHOLD` | Confidence gate (0–1) | `0.5` |
| `TOP_K_RETRIEVAL` | Candidates before reranking | `10` |
| `TOP_K_RERANK` | Final results after reranking | `3` |
| `FAISS_INDEX_PATH` | FAISS index save path | `./data/faiss_index` |
| `BM25_CORPUS_PATH` | BM25 corpus save path | `./data/bm25_corpus.pkl` |

---

## Troubleshooting

**`tool_use_failed` error from Groq**
The agent automatically retries with fallback models. If it persists, the primary model may be temporarily degraded. Wait a few minutes and retry.

**`ModuleNotFoundError`**
Run all pip install commands inside the activated virtual environment (`venv\Scripts\activate` on Windows).

**PostgreSQL connection refused**
Ensure PostgreSQL is running:
```bash
pg_isready -U postgres
```

**Index not found on startup**
The server auto-builds the index from the database. If it fails, run manually:
```bash
python scripts/build_index.py
```

**Groq rate limit (429)**
Free tier has daily token limits (100k tokens/day for `llama-3.3-70b-versatile`). Change `.env` to use a higher-limit model temporarily:
```env
LLM_MODEL=llama-3.1-8b-instant
```

**Foreign key error during seeding**
Run the seed script after clearing old data. The script resets sequences automatically on re-run.

**Frontend can't reach backend**
Ensure backend is running on port 8000. The Vite proxy in `vite.config.js` routes `/api` to `http://localhost:8000`.

**HuggingFace warning about HF_TOKEN**
This is just a warning, not an error. To suppress it, add a free token from [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) to `.env`:
```env
HF_TOKEN=hf_your_token_here
```

---

## License

MIT License — free to use, modify, and distribute.
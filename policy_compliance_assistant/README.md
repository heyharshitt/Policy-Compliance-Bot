

# 🧠 Policy Compliance Intelligence Assistant

An **AI-powered, multi-agent policy compliance system** designed for enterprise-grade reasoning over internal policy documents.

This system goes beyond simple Q&A by combining:

* Multi-agent orchestration
* Hybrid Retrieval-Augmented Generation (RAG)
* Structured outputs
* Deterministic workflows using LangGraph
* Enterprise-ready auditability and compliance reasoning

---

# 🚀 Features

* 🧩 **Multi-Agent Architecture (LangGraph-based)** – specialized agents for query, retrieval, interpretation, compliance, recommendation, and risk assessment
* 🔍 **Hybrid Retrieval** – FAISS semantic search + BM25 keyword search with hybrid ranking
* 📄 **Policy-aware reasoning** – file-wise chunking of DOCX policies
* 🧠 **Structured Outputs with Pydantic** – typed models ensure deterministic outputs and traceability
* 🛡️ **Guardrails & Input Validation** – enforce domain constraints and prevent prompt injection
* ⚡ **FastAPI backend** – scalable microservice for compliance queries
* 🖥️ **Streamlit UI** – user-friendly interface for interacting with the assistant

---

# 📦 Project Structure

```text
policy_compliance_assistant/
│
├── app/
│   ├── agents/            # LangGraph agents: guardrails_agent, query_agent, retrieval_agent, interpretation_agent, compliance_agent, recommendation_agent, risk_agent, response_agent
│   ├── api/               # FastAPI routes & schemas
│   ├── config/            # Settings, GraphState, policy mappings
│   ├── graph/             # LangGraph workflow definitions
│   ├── ingestion/         # DOCX loading, chunking, ingestion pipeline
│   ├── retrieval/         # BM25, FAISS, and hybrid search
│   └── tools/             # Retrieval tool abstraction (policy_retrieval_tool)
│
├── raw_data/              # Policy documents (.docx)
├── vector_store/          # FAISS index storage
├── ui/                    # Streamlit frontend
├── tests/                 # Unit & integration tests
├── requirements.txt
```

---

# ⚙️ Project Setup

## 1. Clone the Repository

```bash
git clone <your-repo-url>
cd policy_compliance_assistant
```

## 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## 4. Ingest Policy Documents

Ensure your `.docx` files exist in:

```text
raw_data/
```

Run the ingestion pipeline:

```bash
python -m policy_compliance_assistant.app.ingestion.ingest_pipeline
```

This pipeline:

1. Loads policy documents
2. Performs file-wise chunking (`chunk_size=800`, `overlap=150`)
3. Generates embeddings using OpenAI models
4. Stores vectors in FAISS (`vector_store/`)

## 5. Run FastAPI Server

```bash
uvicorn policy_compliance_assistant.app.api.main:app --reload
```

Access API at:

```text
http://localhost:8000
```

## 6. Run Streamlit UI

```bash
streamlit run policy_compliance_assistant/ui/streamlit_app.py
```

* Chat-based interface for submitting queries
* Displays compliance reasoning, citations, recommendations, and risk assessment

---

# 🧠 System Architecture

## High-Level Flow

```text
User Query
   ↓
FastAPI Endpoint (/compliance)
   ↓
LangGraph Workflow
   ↓
Multi-Agent Pipeline
   ↓
Hybrid Retrieval (FAISS + BM25)
   ↓
Policy Reasoning & Analysis
   ↓
Structured Response (JSON)
```

---

## Core Components

### 🔹 Multi-Agent System

Current LangGraph agents:

1. **guardrails_agent** → validates query and enforces policy constraints
2. **query_agent** → structures and normalizes user query
3. **retrieval_agent** → performs hybrid retrieval using `policy_retrieval_tool`
4. **interpretation_agent** → interprets retrieved policy chunks, extracts actionable info
5. **compliance_agent** → determines compliance decision (compliant/non-compliant)
6. **recommendation_agent** → generates remediation or recommendations if non-compliant
7. **risk_agent** → assesses risk/impact of non-compliance
8. **response_agent** → formats the final structured response (`FinalResponse` schema)

All agents communicate via a **central GraphState** (Pydantic) to ensure determinism and traceability.

### 🔹 Retrieval Layer

* **FAISS** → semantic similarity
* **BM25** → keyword precision
* **Hybrid ranking** → combines both for top-k results

### 🔹 Structured State

* **Central `GraphState`** shared by all agents
* Ensures deterministic outputs, traceability, and easier debugging

### 🔹 API Layer

* FastAPI microservice
* `/compliance` endpoint
* Guardrails integration for input validation

---

# 🔄 LangGraph Agent Workflow

```text
START
  ↓
guardrails_agent
  ↓
query_agent
  ↓
retrieval_agent
  ↓
interpretation_agent
  ↓
compliance_agent
  ↓
recommendation_agent
  ↓
risk_agent
  ↓
response_agent
END
```

---

## 🛡️ Guardrails Agent

**Purpose:**

* Validate and normalize user input
* Enforce domain-specific constraints

**Responsibilities:**

* Reject irrelevant queries
* Prevent prompt injection
* Ensure query is in compliance scope

---

## 🧠 Query Agent

**Purpose:**

* Transform raw query into structured form

**Outputs:**

* Refined query
* Keywords
* Query intent

---

## 🔍 Retrieval Agent

**Uses:**

* `policy_retrieval_tool`

**Pipeline:**

```text
Query → 
   BM25 Search
 + Vector Search (FAISS)
 → Hybrid Ranking
 → Top-K Chunks
```

**Output:**

* Relevant policy chunks with metadata (`source_file`, `chunk_id`, `categories`)

---

## 🧠 Interpretation Agent

**Purpose:**

* Interpret retrieved policy chunks
* Extract actionable information for compliance assessment

**Outputs:**

* Policy statements relevant to query
* Mapped metadata for downstream reasoning

---

## ✅ Compliance Agent

**Purpose:**

* Core compliance decision-making

**Input:**

* Interpreted policy statements

**Output:**

* Compliance decision (`compliant` / `non-compliant`)

---

## 💡 Recommendation Agent

**Purpose:**

* Generate remediation steps or recommendations if non-compliant

**Outputs:**

* Suggested actions or policy changes
* Contextual guidance

---

## ⚠️ Risk Agent

**Purpose:**

* Assess risk/impact based on compliance decision

**Outputs:**

* Risk score or qualitative assessment
* Potential impact on organization

---

## 🧾 Response Agent

**Purpose:**

* Format final structured response

**Output Schema:**

* Answer
* Explanation
* Citations
* Recommendations
* Risk assessment

---

# 🧱 Ingestion Pipeline

**Steps:**

1. Load DOCX files (`Docx2txtLoader`)
2. File-wise chunking (`chunk_size=800`, `overlap=150`)
3. Generate embeddings (`OpenAIEmbeddings`)
4. Store in FAISS

---

# 🔎 Retrieval System

**Components:**

* **Vector Search (FAISS):** semantic similarity
* **BM25 Search:** exact keyword matching
* **Hybrid Search:** fuses vector + BM25 for final ranking

**Benefits:**

* Vector → semantic understanding
* BM25 → exact policy/legal terminology
* Hybrid → high-accuracy retrieval

---

# 🧠 Key Design Decisions

* **Multi-Agent Architecture** → observability, modularity, explainability
* **Structured Outputs** → typed Pydantic models for deterministic response
* **File-wise Chunking** → prevents cross-policy contamination
* **Hybrid Retrieval (BM25 + FAISS)** → captures semantics + exact terms
* **Guardrails Layer** → input validation & domain enforcement
* **Tool-Based Retrieval** → pluggable, testable, replaceable
* **LangGraph Workflow** → deterministic execution, explicit state transitions
* **Centralized Graph State** → traceable, clean data flow
* **Controlled Corpus** → trusted, static `.docx` files

---

# 📌 Future Improvements

* ElasticSearch-based retrieval
* UI enhancements (chat history, explanation views)
* Policy versioning & update management
* Role-based access control
* Real-time compliance dashboard


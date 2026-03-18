🎯 Slide 1: Title

AI-Powered Policy Compliance Intelligence Assistant
Multi-Agent RAG System for Enterprise Compliance

Harshit

📌 Slide 2: Problem Statement

Organizations maintain large, complex policy documents:

HR policies

Cybersecurity standards (NIST)

Data governance rules

❗ Challenge

Hard to search manually

Time-consuming interpretation

Risk of incorrect compliance decisions

⚠️ Slide 3: Real-World Scenario

Employees ask:

“Can I work remotely from another country?”

“Should I report accidental data exposure?”

“Can I share customer data across regions?”

Problem:

Requires cross-policy reasoning

Needs context-aware decisions

🎯 Slide 4: Objective

Build a system that:

Accepts natural language queries

Provides:

✅ Policy-grounded answers

📄 Citations

💡 Recommendations

⚠️ Risk assessment

🚀 Slide 5: My Solution
🧠 Policy Compliance Intelligence Assistant

A multi-agent, enterprise-grade system using:

LangGraph orchestration

Hybrid RAG (FAISS + BM25)

Structured outputs (Pydantic)

FastAPI + Streamlit

🧱 Slide 6: System Overview
User Query
   ↓
FastAPI (/compliance)
   ↓
LangGraph Workflow
   ↓
Multi-Agent Pipeline
   ↓
Hybrid Retrieval
   ↓
Policy Reasoning
   ↓
Structured Compliance Response
🔄 Slide 7: Multi-Agent Workflow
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
🤖 Slide 8: Agent Roles (Core Slide)
Each agent performs a specialized responsibility
Agent	Role	Why It Matters
🛡️ Guardrails	Validate input, enforce scope	Prevents unsafe/irrelevant queries
🧠 Query	Normalize & structure query	Improves retrieval quality
🔍 Retrieval	Fetch relevant policy chunks	Ensures correct context
📖 Interpretation	Extract meaning from policies	Converts legal text → actionable info
✅ Compliance	Decide compliant/non-compliant	Core business decision
💡 Recommendation	Suggest corrective actions	Helps user take next steps
⚠️ Risk	Assess impact/severity	Adds enterprise value
🧾 Response	Format final output	Structured, API-ready response
💡 Key Insight

👉 Instead of one LLM doing everything:
We split intelligence into specialized agents

Result:

Better accuracy

Explainability

Debuggability

🧠 Slide 9: Why Multi-Agent?
Benefits:

🔍 Observability (step-by-step trace)

🧩 Modular design

🛠️ Easier debugging

📊 Explainable decisions

👉 Critical for compliance systems

🔎 Slide 10: Hybrid Retrieval
Method	Purpose
FAISS	Semantic understanding
BM25	Exact keyword match
🔥 Why Hybrid?

Policies rely on exact wording + context

Improves retrieval accuracy significantly

🧱 Slide 11: Architecture Diagram
                ┌────────────────────┐
                │   User (UI/API)    │
                └─────────┬──────────┘
                          ↓
                ┌────────────────────┐
                │     FastAPI        │
                │  /compliance API   │
                └─────────┬──────────┘
                          ↓
                ┌────────────────────┐
                │   LangGraph Flow   │
                └─────────┬──────────┘
                          ↓
        ┌──────── Multi-Agent System ────────┐
        │ Guardrails → Query → Retrieval     │
        │ → Interpretation → Compliance      │
        │ → Recommendation → Risk → Response │
        └───────────────────────────────────┘
                          ↓
                ┌────────────────────┐
                │ Hybrid Retrieval   │
                │ (BM25 + FAISS)     │
                └─────────┬──────────┘
                          ↓
                ┌────────────────────┐
                │ Vector Store       │
                │ (FAISS Index)      │
                └────────────────────┘
🧬 Slide 12: Ingestion Pipeline
DOCX Policies
   ↓
Loader
   ↓
Chunking (800, overlap 150)
   ↓
Embeddings (OpenAI)
   ↓
FAISS Storage
📂 Slide 13: Code Structure
app/
├── agents/        # 8 agents
├── api/           # FastAPI
├── graph/         # LangGraph
├── retrieval/     # Hybrid search
├── ingestion/     # Data pipeline
├── config/        # GraphState
├── tools/         # Retrieval tool
⚙️ Slide 14: Design Decisions

Multi-agent architecture → modular & explainable

Structured outputs → deterministic

Hybrid retrieval → accuracy

Guardrails → safety

LangGraph → reliability

🧠 Slide 15: Advanced Design

Central GraphState → traceability

Tool-based retrieval → pluggable

Controlled corpus → trusted data

🧾 Slide 16: Output Structure

Answer

Explanation

Citations

Recommendations

Risk assessment

👉 Full compliance intelligence, not just Q&A

🖥️ Slide 17: Demo Flow

User query (UI)

Guardrails validation

Retrieval

Multi-agent reasoning

Final response

🎯 Slide 18: Achievements

Multi-agent compliance system

Hybrid RAG pipeline

Risk-aware outputs

Production-ready API

🚀 Slide 19: Future Work

Policy conflict detection

Compliance scoring

Analytics dashboard

RBAC

🙏 Slide 20: Thank You

Questions?
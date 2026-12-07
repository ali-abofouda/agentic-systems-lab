# AGENTS.md: Agentic Systems Lab Operating Manual

> **Mission:** Guide the user through Sections 15-26 (`Agents Architecture`, `Agentic RAG`, `Autonomous RAG`, `Multi-Agent RAG`, `CRAG`, `Adaptive RAG`, `Persistent Memory`, `VectorLess RAG`, and `Production Patterns`) with deep architectural clarity and clean runnable examples, directly preparing for `M4` (`WhatsApp Restaurant Customer Service Agentic RAG`).

---

## 1. Strict Transcript-Driven Rule
- Never fabricate or jump ahead to lectures the user has not provided yet.
- Wait for the user's transcript, video summary, or code snippet for a lecture/section before writing `docs/` or `notebooks/`.

## 2. Per-Lecture Workflow
For each transcript provided by the user:
1. **Explain clearly in Arabic** (with technical terms in backticks):
   - Core engineering problem the pattern solves.
   - How it works (`State`, `Nodes`, `Edges`, `Routing`, `Tools`, `Memory`).
   - Production trade-offs and how it maps directly to `SofraAI` (`M4` constrained FSM / guardrails) and interview questions.
2. **Document in `docs/<section-folder>/`** in clean Arabic markdown (with Mermaid diagrams where helpful, BiDi-safe backticks, and **zero emojis**).
3. **Implement clean runnable examples in `notebooks/<section-folder>/`** (clean Python / `.ipynb`, type hints, zero emojis, no hardcoded API keys; default to `ChatGroq` / `ChatGoogleGenerativeAI` with `.env` loading).
4. **Sync important new terms or interview Q&A** to `D:\Code\ai-ml\interview-prep` when relevant, and keep `README.md`, `D:\Code\ai-ml\SYNC.md`, and `D:\Code\ai-ml\45_DAY_MASTER_PLAN.md` updated.

## 3. Code & Formatting Standards
- **Zero Emojis** across all files, notebooks, comments, and markdown docs.
- Never commit `.env` or API keys.
- Keep `Fine-Tuning` topics inside `D:\Code\ai-ml\fine-tuning-lab`.

# Agentic Systems & LangGraph Lab

معمل عملي وهندسي موحد لدراسة وتطبيق معماريات الوكلاء الذكيين (`AI Agents`) و`LangGraph` وأنماط الـ `Agentic RAG` المتقدمة (`Foundations` -> `LangGraph` -> `ReAct` -> `Agentic RAG` -> `Multi-Agent` -> `CRAG` -> `Adaptive RAG` -> `Memory` -> `Evaluation`).

* لوحة المزامنة المركزية: [SYNC.md](file:///D:/Code/ai-ml/SYNC.md)
* دليل تشغيل الوكيل: [AGENTS.md](./AGENTS.md)
* المشاريع التطبيقية المستقلة (`sql-data-explorer-agent`, `task-notes-agent`, `repomind-agent`): انتقلت إلى `D:\Code\ai-ml\projects\`.

---

## هيكل المعمل (Lab Architecture)

```text
agentic-systems-lab/
├── README.md          # خارطة الدراسة المرتبة (01-15)
├── AGENTS.md          # قواعد التشغيل والتوثيق والتطبيق للوكيل
├── requirements.txt   # الحزم الأساسية (LangGraph, LangChain, Groq, Gemini, LangSmith)
├── .env.example       # قالب متغيرات البيئة (بدون أسرار)
├── .gitignore         # قواعد تجاهل البيئة الافتراضية والأسرار والمخرجات المؤقتة
├── docs/              # الشرح المعماري العميق بالعربية لكل مرحلة (01..05+)
└── notebooks/         # دفاتر وكود التطبيق العملي مطابقة لنفس الترقيم (01..05+)
```

---

## خارطة الدراسة المرتبة (`01–15`)

| # | المجلد / الموضوع | التوثيق (`docs/`) | التطبيق (`notebooks/`) | الحالة |
| :---: | :--- | :--- | :--- | :---: |
| **01** | **Agentic AI Foundations** (`AI Agents vs Agentic AI`, `SDLC`) | [01-agentic-ai-foundations](./docs/01-agentic-ai-foundations/README.md) | `notebooks/01-agentic-ai-foundations/` (`stages` + `playground`) | مكتمل |
| **02** | **LangChain Modern Updates** (`v1+`, `create_agent`, `Structured Output`) | [02-langchain-modern-updates](./docs/02-langchain-modern-updates/README.md) | `notebooks/02-langchain-modern-updates/` (`stages` + `playground`) | مكتمل |
| **03** | **LangGraph Fundamentals** (`Pregel`, `StateGraph`, `Reducers`, `Checkpointing`) | [03-langgraph-fundamentals](./docs/03-langgraph-fundamentals/README.md) | `notebooks/03-langgraph-fundamentals/` (`stages` + `playground`) | مكتمل |
| **04** | **Agents Architecture** (`ReAct`, `Memory`, `Streaming`, `Studio`) | [04-agents-architecture](./docs/04-agents-architecture/README.md) | `notebooks/04-agents-architecture/` | مكتمل (`6/6`) |
| **05** | **Agentic RAG** (`Basic`, `ReAct RAG`, `Multi-Tool`, `Dual-Index`) | [05-agentic-rag](./docs/05-agentic-rag/README.md) | `notebooks/05-agentic-rag/` | مكتمل |
| **06** | **Autonomous RAG** (`CoT`, `Self-Reflection`, `Query Planning`, `Synthesis`) | [06-autonomous-rag](./docs/06-autonomous-rag/README.md) | `notebooks/06-autonomous-rag/` | مكتمل (`6/6`) |
| **07** | **Multi-Agent RAG** (`Network`, `Supervisor`, `Hierarchical`) | [07-multi-agent-rag](./docs/07-multi-agent-rag/README.md) | `notebooks/07-multi-agent-rag/` | مكتمل (`4/4`) |
| **08** | **Corrective RAG (CRAG)** | قادم | قادم | قيد الانتظار |
| **09** | **Adaptive RAG** | قادم | قادم | قيد الانتظار |
| **10** | **Persistent Memory** | قادم | قادم | قيد الانتظار |
| **11** | **Cache RAG With LangGraph** | مراجعة مقارنة | — | قيد الانتظار |
| **12** | **VectorLess RAG With PageIndex** | قادم | قادم | قيد الانتظار |
| **13** | **Guardrails** | مراجعة مقارنة | — | قيد الانتظار |
| **14** | **LLM Gateways** | مراجعة مقارنة | — | قيد الانتظار |
| **15** | **Chatbot And RAG Evaluation** | مراجعة مقارنة | — | قيد الانتظار |

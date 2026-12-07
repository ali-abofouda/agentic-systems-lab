# Agentic Systems & LangGraph Lab

معمل عملي وهندسي مستقل لدراسة وتطبيق معماريات الوكلاء الذكيين (`AI Agents`) وأنماط الـ `Agentic RAG` المتقدمة (`LangGraph`, `Multi-Agent`, `CRAG`, `Adaptive RAG`, `Persistent Memory`, `MCP`) تمهيداً لبناء المشروع الإنتاجي الثالث (`WhatsApp Restaurant Agentic RAG`).

* لوحة المزامنة المركزية: [SYNC.md](file:///D:/Code/ai-ml/SYNC.md)
* لوحة المعالم المرنة: [45_DAY_MASTER_PLAN.md](file:///D:/Code/ai-ml/45_DAY_MASTER_PLAN.md)
* دليل تشغيل الوكيل: [AGENTS.md](./AGENTS.md)

---

## هيكل المعمل (Lab Architecture)

```text
agentic-systems-lab/
├── README.md          # خارطة الدراسة وجدول متابعة الموضوعات
├── AGENTS.md          # قواعد التشغيل والتوثيق والتطبيق للوكيل
├── requirements.txt   # الحزم الأساسية (LangGraph, LangChain, Groq, Gemini, LangSmith)
├── .env.example       # قالب متغيرات البيئة (بدون أسرار)
├── .gitignore         # قواعد تجاهل البيئة الافتراضية والأسرار والمخرجات المؤقتة
├── docs/              # الشرح المعماري العميق بالعربية لكل موضوع + ربط الإنتاج
├── notebooks/         # دفاتر وكود التطبيق العملي (Clean Python / Jupyter)
└── projects/          # مشاريع جانبية مستقلة (لكل مشروع مستودع GitHub خاص)
```

---

## خارطة الدراسة (Agentic Systems Roadmap)

| الموضوع | التوثيق (`docs/`) | التطبيق (`notebooks/`) | الحالة |
| :--- | :--- | :--- | :--- |
| **Agents Architecture** | [agents-architecture](./docs/agents-architecture/README.md) | `notebooks/agents-architecture/` | قيد التنفيذ |
| **Agentic RAG** | قادم | قادم | قيد الانتظار |
| **Autonomous RAG** | قادم | قادم | قيد الانتظار |
| **Multi-Agent RAG** | قادم | قادم | قيد الانتظار |
| **Corrective RAG (CRAG)** | قادم | قادم | قيد الانتظار |
| **Adaptive RAG** | قادم | قادم | قيد الانتظار |
| **Persistent Memory** | قادم | قادم | قيد الانتظار |
| **Cache RAG With LangGraph** | مراجعة مقارنة | — | قيد الانتظار |
| **VectorLess RAG With PageIndex** | قادم | قادم | قيد الانتظار |
| **Guardrails** | مراجعة مقارنة | — | قيد الانتظار |
| **LLM Gateways** | مراجعة مقارنة | — | قيد الانتظار |
| **Chatbot And RAG Evaluation** | مراجعة مقارنة | — | قيد الانتظار |

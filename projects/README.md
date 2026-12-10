# Agentic Side Projects (`مشاريع الوكلاء الجانبية`)

هذا المجلد مخصص للمشاريع التطبيقية الجانبية المبنية على معماريات الوكلاء (`LangGraph`, `ReAct`, `Multi-Agent`, `Agentic RAG`).

> **قاعدة المستودعات المستقلة:** كل مجلد فرعي هنا (`projects/<project-name>/`) مُستثنى من `.gitignore` الخاص بـ `agentic-systems-lab` بحيث يمتلك `.git` ومستودع `GitHub` مستقلاً خاصاً به، مع توثيق رابطه هنا في الفهرس.

---

## فهرس المشاريع

| المشروع | الوصف | المعمارية | مستودع `GitHub` | الحالة |
| :--- | :--- | :--- | :--- | :--- |
| [sql-data-explorer-agent](./sql-data-explorer-agent/README.md) | محلل قواعد بيانات `SQLite` ذاتي التصحيح ومقيّد للقراءة فقط | `LangGraph ReAct` + `Read-Only SQL Guard` + `Pydantic` | [sql-data-explorer-agent](https://github.com/ali-abofouda/sql-data-explorer-agent) | مكتمل (`14/14` اختبارات) |
| [task-notes-agent](./task-notes-agent/README.md) | مساعد مهام وملاحظات بذاكرة دائمة وبث حي للتوكنز | `LangGraph ReAct` + `SqliteSaver` + `astream_events` | [task-notes-agent](https://github.com/ali-abofouda/task-notes-agent) | مكتمل (`5/5` اختبارات) |
| [repomind-agent](./repomind-agent/docs/IMPLEMENTATION_PLAN.md) | وكيل تحليل الكود وتقييم أثر التعديلات (`AST Code RAG + Git + Tests`) | `Dual-Index Agentic RAG` + `Static Tools` + `SqliteSaver` | قادم | مخطط (خطة البناء جاهزة) |

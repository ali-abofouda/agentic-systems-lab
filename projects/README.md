# Agentic Side Projects (`مشاريع الوكلاء الجانبية`)

هذا المجلد مخصص للمشاريع التطبيقية الجانبية المبنية على معماريات الوكلاء (`LangGraph`, `ReAct`, `Multi-Agent`, `Agentic RAG`).

> **قاعدة المستودعات المستقلة:** كل مجلد فرعي هنا (`projects/<project-name>/`) مُستثنى من `.gitignore` الخاص بـ `agentic-systems-lab` بحيث يمتلك `.git` ومستودع `GitHub` مستقلاً خاصاً به، مع توثيق رابطه هنا في الفهرس.

---

## فهرس المشاريع

| المشروع | الوصف | المعمارية | مستودع `GitHub` | الحالة |
| :--- | :--- | :--- | :--- | :--- |
| [sql-data-explorer-agent](./sql-data-explorer-agent/docs/IMPLEMENTATION_PLAN.md) | محلل قواعد بيانات `SQLite` ذاتي التصحيح ومقيّد للقراءة فقط | `LangGraph ReAct` + `Read-Only SQL Guard` | قادم | قيد البناء (الخطة والتوثيق جاهزان) |

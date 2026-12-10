# بناء أدوات متعددة لوكيل Agentic RAG (`Multi-Tool Agentic RAG`)

> **المفهوم المحوري:** استخدام نمط المصنع (`Tool Factory Pattern`) لبناء أدوات استرجاع قابلة لإعادة الاستخدام لعدة مصادر معرفة داخلية (`FAISS`)، ودمجها مع أدوات خارجية (`Wikipedia`, `ArXiv`) داخل وكيل `ReAct` واحد.

---

## 1. المشكلة الهندسية التي يحلها النمط

في بيئات الشركات، لا توجد البيانات في ملف واحد ولا في مصدر واحد؛ غالباً ما تكون موزعة بين:
- **مستندات داخلية متخصصة** (مثل: مواصفات معمارية خاصة بالشركة، وملاحظات تجارب فريق البحث).
- **مصادر معرفة خارجية** (مثل: `ArXiv` للأوراق العلمية الحديثة و`Wikipedia` للتعريفات العامة).

كتابة كود تحميل وتقطيع وفهرسة منفصل لكل ملف يسبب تكراراً (`Code Duplication`) وصعوبة في الصيانة. الحل هو بناء **دالة مصنع (`Tool Factory`)** تحوّل أي ملف أو قاعدة نصية إلى أداة `LangGraph` موحدة بالاسم والوصف المناسبين.

---

## 2. نمط مصنع الأدوات (`Tool Factory Pattern`)

الدالة `make_retriever_tool_from_text(file_path, name, description)` تنفذ 4 خطوات موحدة:
1. **التحميل:** `TextLoader(file_path, encoding="utf-8").load()`
2. **التقطيع:** `RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)`
3. **الفهرسة:** `FAISS.from_documents(chunks, embeddings).as_retriever()`
4. **التغليف كأداة:** تغليف دالة البحث عبر `@tool(name, description=description)` التي تستقبل `query: str` وتعيد النص المدمج (`str`).

*(ملاحظة هندسية مهمة: استخدام `@tool` مع معامل صريح `query: str` بدلاً من كلاس `Tool(...)` القديم يمنع توليد معامل `__arg1` غير الواضح الذي ترفضه بعض واجهات التحقق الصارمة مثل `Groq`).*

---

## 3. المعمارية وتوزيع الأدوات (`Mermaid`)

```mermaid
flowchart LR
    START((START)) --> REACT["create_react_agent (LLM + Prompt)"]
    REACT -->|Proprietary Specs| T1["Tool: internal_tech_docs (FAISS)"]
    REACT -->|Experiment Notes| T2["Tool: internal_research_notes (FAISS)"]
    REACT -->|Academic Papers| T3["Tool: arxiv_search (ArXiv)"]
    REACT -->|General Concepts| T4["Tool: wikipedia (Wikipedia)"]
    T1 -->|Context| REACT
    T2 -->|Context| REACT
    T3 -->|Context| REACT
    T4 -->|Context| REACT
    REACT -->|Synthesized Answer| END((END))
```

---

## 4. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | الأثر في الإنتاج | المعالجة المطلوبة |
| :--- | :--- | :--- |
| **تضخم قائمة الأدوات (`Tool Bloat`)** | تمرير عدد كبير من الأدوات يستهلك توكنز الـ `System Prompt` ويشتت اختيار الـ `LLM` | تجميع المصادر المتشابهة أو استخدام `Router` قبل الوكيل عند تجاوز 7–10 أدوات |
| **تكرار بناء الفهرس (`Re-indexing`)** | بناء `FAISS` عند كل تشغيل يبطئ الإقلاع | فصل مرحلة `Ingestion` (بناء وحفظ الفهرس مسبقاً) عن مرحلة التشغيل (`Runtime`) |
| **تداخل الأوصاف (`Overlapping Descriptions`)** | تشابه وصف `internal_tech_docs` و`internal_research_notes` يسبب استدعاء الأداة الخطأ | كتابة حدود واضحة في `description` توضح محتوى كل مصدر بدقة |

---

## 5. الإسقاط على مشروع `SofraAI` (`M4`)

- **إعادة استخدام نمط المصنع (`DRY`):** نفس فكرة `make_retriever_tool_from_text` نطبقها لبناء `make_tenant_menu_retriever(tenant_id)` حيث يحقن النظام معرف المطعم (`tenant_id`) داخل فلتر الاسترجاع (`Qdrant Filter`) بدون أي تدخل من الـ `LLM`.
- **فصل الأدوات الداخلية عن الخارجية:** في `SofraAI` نكتفي بالأدوات الداخلية المعتمدة (أداة المنيو + أداة السياسات والحساسية + أدوات السلة الحتمية) ولا ندمج `ArXiv` أو `Wikipedia` لأنها خارج نطاق خدمة المطعم.

---

## 6. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **لماذا نستخدم نمط الـ `Factory Function` عند إنشاء عدة `Retriever Tools`؟**
   - لتوحيد إعدادات الـ `Chunking`، الترميز (`UTF-8`)، حد النتائج (`k`)، وصياغة المخرجات في مكان واحد (`DRY`) دون تكرار الكود لكل قاعدة بيانات.
2. **ما الذي يحدد دقة اختيار الـ `Agent` عندما يمتلك 4 أدوات بحث مختلفة؟**
   - دقة `name` و`description` لكل أداة، إضافةً إلى وضوح معاملات الدالة (`query: str`) والـ `System Prompt`.
3. **ما الفرق بين تغليف الدالة بـ `@tool` واستخدام كلاس `Tool(...)` القديم مع مزودين مثل `Groq`؟**
   - كلاس `Tool(...)` يولّد معامل `__arg1` افتراضياً، بينما `@tool` يقرأ اسم المعامل الصريح (`query: str`) و`Type Hints` فيتوافق مع التحقق الصارم للـ `JSON Schema` لدى `Groq` و`OpenAI`.

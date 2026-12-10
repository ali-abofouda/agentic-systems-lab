# Agentic RAG متعدد الفهارس — الجزء الأول: الفهرسة وبناء أدوات الاسترجاع (`Dual-Index Agentic RAG: Setup & Tools`)

> **المفهوم المحوري:** فصل المعرفة إلى **قاعدتي متجهات مستقلتين (`LangGraph DB` و`LangChain DB`)** وتغليف كل منهما عبر `create_retriever_tool`، تمهيداً لبناء حلقة التقييم وإعادة الصياغة (`Grade -> Rewrite -> Generate`) في الجزء الثاني.

---

## 1. المشكلة الهندسية التي يحلها النمط

عندما يحتوي نظام واحد على مستندات تقنية متشابهة ظاهرياً لكنها تنتمي لمجالات مختلفة (مثل: وثائق `LangGraph` مقابل وثائق `LangChain`):
- وضعها في `Vector DB` واحدة يزيد الضوضاء ويخلط المقاطع المسترجعة.
- الحل هو **عزلها في قاعدتي متجهات منفصلتين**، ثم منح الـ `Agent` أداتين مستقلتين ليختار القاعدة الصحيحة حسب نية السؤال، مع إضافة بوابة فحص جودة السياق (`Grade Documents`) وإعادة كتابة السؤال (`Rewrite`) إذا لم يكن السياق كافياً.

---

## 2. المعمارية المستهدفة الكاملة (`Mermaid`)

```mermaid
flowchart LR
    START((START)) --> AGENT["agent (LLM + 2 Retriever Tools)"]
    AGENT -->|Needs Retrieval| RET["retrieve (ToolNode: LangGraph DB / LangChain DB)"]
    AGENT -->|Direct Answer| END((END))
    RET --> GRADE{"grade_documents (Relevant?)"}
    GRADE -->|Yes| GEN["generate (Summary / Answer)"]
    GRADE -->|No| REWRITE["rewrite (Refine Query)"]
    REWRITE --> AGENT
    GEN --> END
```

*(في هذا الجزء نجهز طبقة البيانات وأدوات الاسترجاع: `LangGraph Vector Store` و`LangChain Vector Store` عبر `create_retriever_tool`، على أن تُبنى عقد `agent` و`grade_documents` و`rewrite` و`generate` في الجزء الثاني).*

---

## 3. خطوات التنفيذ في الجزء الأول

1. **تحميل المستندات (`WebBaseLoader`):**
   - مجموعة روابط لصفحات `LangGraph`، ومجموعة روابط منفصلة لصفحات `LangChain`.
   - دمج قوائم المستندات الناتجة (`[doc for sublist in docs for doc in sublist]`).
2. **التقطيع (`RecursiveCharacterTextSplitter`):**
   - تقطيع النصوص بحجم `chunk_size=2000` وتداخل `chunk_overlap=200` (أو `1000/150` حسب حجم السياق).
3. **الفهرسة المزدوجة (`Dual FAISS Vector Stores`):**
   - فهرس أول `vectorstore_langgraph` $\leftarrow$ `retriever_langgraph`.
   - فهرس ثانٍ `vectorstore_langchain` $\leftarrow$ `retriever_langchain`.
4. **التحويل إلى أدوات (`create_retriever_tool`):**
   - `retriever_tool_langgraph`: `"Search and run information about LangGraph..."`
   - `retriever_tool_langchain`: `"Search and run information about LangChain..."`
   - تجميع الأداتين في `tools = [retriever_tool_langgraph, retriever_tool_langchain]`.

---

## 4. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | الأثر في الإنتاج | المعالجة المطلوبة |
| :--- | :--- | :--- |
| **`chunk_size=2000` مقابل `500`** | المقاطع الكبيرة (`2000`) تحفظ سياقاً أغنى، لكنها تستهلك توكنز أكثر عند استرجاع `k=4` | موازنة `chunk_size` مع حدود `Context Window` وميزانية التوكنز |
| **تعدد الفهارس (`Multi-Index`)** | يرفع دقة الاسترجاع، لكنه يضاعف مساحة التخزين وإدارة التحديثات | استخدام `Collections` أو `Metadata Filtering` في `Qdrant` عند التشابه الهيكلي |
| **`create_retriever_tool`** | أسرع وأنظف من كتابة غلاف يدوي لكل `Retriever` | التأكد من وضوح `name` و`description` لتفادي اختيار القاعدة الخطأ |

---

## 5. الإسقاط على مشروع `SofraAI` (`M4`)

- **نفس مبدأ الفصل بين الفهارس:** فصل فهرس المنيو والأصناف (`Menu Index`) عن فهرس السياسات والمناطق والحساسية (`Policy Index`) يمنع تداخل استرجاع الأسعار مع نصوص الشروط.
- **التمهيد لـ `CRAG`:** عقدة التقييم (`grade_documents`) وإعادة الصياغة (`rewrite`) في هذا المخطط هي الأساس الذي يمنع توليد إجابات من مقاطع ضعيفة الصلة.

---

## 6. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **متى تفصل البيانات إلى أكثر من `Vector Store` بدلاً من جمعها في قاعدة واحدة؟**
   - عندما تختلف المجالات الدلالية للمستندات (مثل `LangGraph` مقابل `LangChain`) أو تختلف صلاحيات الوصول ومعدلات التحديث، لأن الفصل يقلل التداخل الدلالي ويرفع دقة `Top-K`.
2. **ما وظيفة `create_retriever_tool`؟**
   - دالة مساعدة في `LangChain` تحول أي `BaseRetriever` مباشرة إلى `Tool` باسم ووصف ومعامل بحث قياسي (`query`) جاهز للربط مع الـ `LLM` عبر `bind_tools`.

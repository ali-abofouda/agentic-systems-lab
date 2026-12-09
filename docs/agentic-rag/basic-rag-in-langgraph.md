# بناء خط RAG الأساسي داخل LangGraph (`Basic RAG in LangGraph`)

> **المفهوم المحوري:** تحويل خط الـ `RAG` الخطي (`Document Ingestion -> FAISS Vector Store -> Retriever -> LLM Responder`) إلى عقد وحالة مهيكلة (`Pydantic RAGState`) داخل `LangGraph` تمهيداً لإضافة قرار الوكيل (`ReAct`) في الخطوة التالية.

---

## 1. المشكلة الهندسية التي يحلها النمط

لكي نتمكن من بناء `Agentic RAG` حقيقي (يقرر فيه الوكيل متى يسترجع، ومتى يعيد الصياغة، ومتى يرفض)، نحتاج أولاً إلى تفكيك خط الـ `RAG` من سلسلة جامدة (`LCEL Chain`) إلى **عقد مستقلة (`Nodes`) وحالة صريحة (`Explicit State`)** داخل `LangGraph`، بحيث:
- يمكن فحص المستندات المسترجعة (`retrieved_docs`) في منتصف المسار.
- يتم التحقق من أنواع البيانات وقت التشغيل باستخدام `Pydantic BaseModel`.
- يمكن لاحقاً إضافة عقد تقييم (`Grader`) أو توجيه (`Router`) بين `retriever` و`responder`.

---

## 2. مكونات التطبيق (`Ingestion`, `Pydantic State`, `Nodes`, `Graph`)

### أ. تجهيز البيانات والمتجهات (`Document Preprocessing & Vector Store`)
1. **التحميل (`WebBaseLoader`):** جلب المقالات التقنية من الويب (مقالتا `Lilian Weng` حول `Autonomous Agents` و`Diffusion Models`).
2. **التقطيع (`RecursiveCharacterTextSplitter`):** تقسيم النصوص إلى مقاطع بحجم `chunk_size=500` وتداخل `chunk_overlap=50` للحفاظ على السياق عند الحدود.
3. **التضمين والتخزين (`Embeddings + FAISS`):** تحويل المقاطع إلى متجهات وتخزينها في `FAISS Vector Store`، ثم استخراج واجهة `retriever = vectorstore.as_retriever()`.

### ب. حالة الـ `Graph` باستخدام `Pydantic` (`RAGState`)
بدلاً من `TypedDict`، نستخدم هنا `Pydantic BaseModel` لفرض التحقق الصارم من الأنواع:

```python
class RAGState(BaseModel):
    question: str
    retrieved_docs: list[Document] = Field(default_factory=list)
    answer: str = ""
```

- إذا مُرر نوع خاطئ لـ `question` أو `retrieved_docs`، يرفع `LangGraph` خطأ تحقق فوراً (`ValidationError`).
- داخل العقد نصل للحقول بـ `state.question` بدلاً من `state["question"]`.

### ج. العقد وتدفق الرسم البياني (`Mermaid`)

```mermaid
flowchart LR
    START((START)) --> RET["retriever (retrieve_docs)"]
    RET -->|populates retrieved_docs| RESP["responder (generate_answer)"]
    RESP -->|populates answer| END((END))
```

1. **عقدة `retriever` (`retrieve_docs`):** تستدعي `retriever.invoke(state.question)` وتُعيد `RAGState(question=state.question, retrieved_docs=docs)`.
2. **عقدة `responder` (`generate_answer`):** تدمج `page_content` للمستندات المسترجعة في `context` وتمررها مع `state.question` إلى الـ `LLM` لتوليد الإجابة النهائية.

---

## 3. لماذا يُعد هذا خطوة تمهيدية وليس `Agentic RAG` كاملاً؟

هذا التصميم ما زال **خطياً (`Retriever -> Responder`)** لأن كل سؤال يمر إجبارياً عبر `retriever` أولاً. لكنه يؤسس البنية التي سنحولها في الدرس التالي إلى وكيل `ReAct` حقيقي يقرر بنفسه: هل يستدعي أداة الاسترجاع أم يجيب مباشرة، وهل يحتاج لدورة استرجاع إضافية أم لا.

---

## 4. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | الأثر في الإنتاج | المعالجة المطلوبة |
| :--- | :--- | :--- |
| **`Pydantic State` مقابل `TypedDict`** | `Pydantic` أبطأ بشكل طفيف جداً بسبب التحقق لكنه يمنع أخطاء البيانات الصامتة | استخدام `Pydantic` عند حدود البيانات المعقدة أو القواعد الصارمة |
| **`FAISS` في الذاكرة مقابل `Qdrant`** | `FAISS` ممتاز للتجارب السريعة لكنه لا يدعم العزل متعدد المستأجرين ولا التحديث الموزع بسهولة | استخدام `Qdrant` أو `pgvector` في الإنتاج |
| **دمج السياق (`Stuffing`)** | تمرير عدد كبير من المقاطع يضخم الـ `Prompt` | ضبط `k` (مثل `k=4`) وحجم `chunk_size=500` وتفعيل `Reranking` عند الحاجة |

---

## 5. الإسقاط على مشروع `SofraAI` (`M4`)

- **التمثيل الصارم للحالة (`Pydantic State`):** في `SofraAI` نستخدم `Pydantic` لضمان عدم دخول قيم فاسدة في حالة السلة (`CartState`) أو بيانات المستأجر (`tenant_id`).
- **فصل `Retriever` كعقدة مستقلة:** فصل عقدة الاسترجاع عن عقدة التوليد يتيح لنا في `M4` إدخال بوابة فحص (`CRAG / Grader`) بينهما للتأكد من أن أصناف المنيو المسترجعة تخص المطعم المطلوب فعلاً قبل عرضها للعميل.

---

## 6. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **ما الفرق بين استخدام `TypedDict` و`Pydantic BaseModel` كـ `State` في `LangGraph`؟**
   - `TypedDict` يقدم فحص أنواع ساكن (`Static Type Hints`) فقط أثناء التطوير، بينما `Pydantic BaseModel` ينفذ تحققاً فعلياً وقت التشغيل (`Runtime Validation`) وقيم افتراضية (`default_factory`).
2. **لماذا نفصل الـ `RAG` إلى عقدتين (`retriever` و`responder`) في `LangGraph` بدل دمجهم في سلسلة `LCEL` واحدة؟**
   - لأن الفصل يسمح بفحص `retrieved_docs` في الـ `State`، وإضافة فروع شرطية (`Conditional Edges`) للتوجيه، أو إعادة المحاولة (`Self-Correction`)، أو إيقاف المسار للتنقيح.

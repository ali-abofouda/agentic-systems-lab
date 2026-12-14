# سلسلة التفكير مع RAG (`Chain of Thoughts With RAG`)

> **المفهوم المحوري:** بدلاً من تحويل السؤال المعقد إلى استعلام بحث واحد يضيع فيه المعنى الوسيط، يقوم الوكيل بتفكيك السؤال إلى **خطوات استدلالية مرحلية (`Reasoning Sub-Steps`)**، وينفذ استرجاعاً مستقلاً لكل خطوة، ثم يدمج السياق لتوليد إجابة شاملة.

---

## 1. المشكلة الهندسية التي يحلها النمط

عند طرح سؤال مركّب متعدد الجوانب (مثل: *"ما التجارب الإضافية في تقييم المحوّلات `Transformer Evaluation`؟"*):
- البحث المباشر بمتجه واحد (`Single Vector Search`) يميل إلى جلب المقاطع القريبة من صياغة السؤال العامة فقط، ويفوّت التفاصيل الوسيطة أو الفئات الفرعية.
- **`Chain of Thoughts (CoT) + RAG`** يعالج ذلك بتحويل السؤال إلى `2–3` خطوات تفكير متوسطة أولاً، ثم الاسترجاع لكل خطوة (`Retrieve per Step`)، وأخيراً التركيب النهائي للإجابة.

---

## 2. مكونات التطبيق (`State`, `Nodes`, `model_copy`)

### أ. حالة الـ `Graph` باستخدام `Pydantic` (`RAGCoTState`)
```python
class RAGCoTState(BaseModel):
    question: str
    sub_steps: list[str] = Field(default_factory=list)
    retrieved_docs: list[Document] = Field(default_factory=list)
    answer: str = ""
```

### ب. نمط التحديث الآمن عبر `state.model_copy(update={...})`
بدلاً من إعادة كتابة كل الحقول يدوياً عند إرجاع الحالة الجديدة من كل عقدة، نستخدم ميزة `Pydantic`:
```python
return state.model_copy(update={"sub_steps": sub_steps})
```
والتي تُنشئ نسخة محدثة من الكائن مع تعديل الحقل المحدد فقط والحفاظ على بقية الحقول كما هي.

### ج. العقد الثلاث وتدفق الرسم البياني (`Mermaid`)

```mermaid
flowchart LR
    START((START)) --> PLAN["planner (plan_steps)"]
    PLAN -->|populates sub_steps| RET["retriever (retrieve_per_step)"]
    RET -->|aggregates retrieved_docs| RESP["responder (generate_answer)"]
    RESP -->|synthesizes answer| END((END))
```

1. **`planner` (`plan_steps`):** يطلب من الـ `LLM` تقسيم السؤال إلى `2–3` خطوات استدلالية (`Break the question into 2 to 3 reasoning steps`)، وينظف الأسطر ويخزنها في `sub_steps`.
2. **`retriever` (`retrieve_per_step`):** يمر على كل خطوة في `state.sub_steps`، ويستدعي `retriever.invoke(step)`، ويجمع النتائج داخل `all_docs` ثم يحدث `retrieved_docs`.
3. **`responder` (`generate_answer`):** يدمج المستندات المسترجعة في `context` ويطلب من الـ `LLM` صياغة إجابة نهائية متماسكة تجيب عن `state.question`.

---

## 3. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | الأثر في الإنتاج | المعالجة المطلوبة |
| :--- | :--- | :--- |
| **تكرار المستندات (`Duplicate Chunks`)** | الاسترجاع لكل خطوة قد يعيد نفس المقطع أكثر من مرة مما يضخم الـ `Context` | إزالة التكرار (`Deduplication`) بناءً على `(source, page_content)` قبل التوليد |
| **هشاشة تقسيم الأسطر (`split("\n")`)** | قد يضيف الـ `LLM` جملة تمهيدية فتُعامل كخطوة بحث غير مفيدة | استخدام `with_structured_output` بقائمة صريحة `steps: list[str]` |
| **الكمون والتكلفة (`Latency & Cost`)** | نداء `LLM` إضافي للتخطيط + عدة نداءات استرجاع | تنفيذ نداءات الاسترجاع بالتوازي (`Async / ThreadPool`) وتحديد سقف للخطوات (`2–3`) |

---

## 4. الإسقاط على مشروعي `RepoMind` و`SofraAI` (`M4`)

- **في `RepoMind`:** مثالي لأسئلة تحليل الأثر المركبة؛ يقسّم الوكيل السؤال إلى خطوات تفكير (تحديد الدالة $\leftarrow$ تتبع المستدعين $\leftarrow$ فحص الاختبارات) ويسترجع سياقاً لكل خطوة قبل إصدار التقرير.
- **في `SofraAI` (`M4`):** لا نفعّل `CoT Planning` للطلبات البسيطة (لتقليل زمن رد الواتساب)، ونقتصر به على الاستفسارات المعقدة التي تشمل مقارنة عدة أصناف مع شروط الحساسية والتوصيل.

---

## 5. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **ما الفرق بين `CoT Planning` في `RAG` وبين استعلام بحث واحد؟**
   - استعلام واحد يعتمد على تمثيل دلالي واحد للسؤال كله، بينما `CoT + RAG` يفكك السؤال إلى خطوات تفكير متوسطة ويبحث لكل خطوة على حدة، مما يرفع `Recall` للأسئلة متعددة الجوانب.
2. **ما فائدة `state.model_copy(update={...})` مع `Pydantic` في `LangGraph`؟**
   - تحافظ على عدم قابلية التعديل المباشر (`Immutability`) وتختصر كود تحديث الحقول دون إعادة تمرير كل حقول الـ `State` يدوياً.
3. **ما أكبر مشكلة عند استخدام `response.split("\n")` لاستخراج الخطوات؟**
   - قد يتضمن الرد نصوصاً تمهيدية أو ترقيماً يفسد جودة الاسترجاع؛ الحل الإنتاجي هو استخدام `with_structured_output` لإرجاع `list[str]` مباشرة.

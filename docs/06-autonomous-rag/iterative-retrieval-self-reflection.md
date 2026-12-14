# الاسترجاع التكراري مع التأمل الذاتي (`Iterative Retrieval With Self-Reflection`)

> **المفهوم المحوري:** دمج **التأمل الذاتي (`Self-Reflection`)** مع **إعادة صياغة الاستعلام (`Query Refinement`)** في حلقة واحدة؛ فإذا قيّم الناقد الإجابة بأنها غير مكتملة، لا نعيد البحث بنفس السؤال حرفياً بل نُحسّن الاستعلام (`refined_question`) ونعيد الاسترجاع حتى تتحقق الثقة أو نبلغ سقف المحاولات.

---

## 1. المشكلة الهندسية التي يحلها النمط

في `Self-Reflection` المجرد، إذا رفض الناقد الإجابة وعاد المسار مباشرة إلى `retriever` بنفس السؤال الأصلي، فغالباً ما يعيد المتجر المتجهي نفس المقاطع غير الكافية.

**الحل في `Iterative Retrieval`:** إدخال عقدة **`refine`** بين **`reflect`** و**`retrieve`** لتوليد صياغة بحث أدق (`refined_question`) بناءً على الفجوة التي ظهرت في المحاولة الأولى.

---

## 2. مكونات التطبيق (`State`, `Nodes`, `Graph`)

### أ. حالة الـ `Graph` (`IterativeRAGState`)
```python
class IterativeRAGState(BaseModel):
    question: str
    refined_question: str = ""
    retrieved_docs: list[Document] = Field(default_factory=list)
    answer: str = ""
    verified: bool = False
    attempts: int = 0
```

### ب. تدفق الرسم البياني (`Mermaid`)

```mermaid
flowchart LR
    START((START)) --> RET["retrieve (uses refined_question or question)"]
    RET --> ANS["answer (generate_answer, attempts + 1)"]
    ANS --> REFL["reflect (reflect_on_answer -> verified?)"]
    REFL -->|verified == True OR attempts >= 2| END((END))
    REFL -->|verified == False & attempts < 2| REF["refine (refine_query -> refined_question)"]
    REF --> RET
```

### ج. العقد الأربع
1. **`retrieve` (`retrieve_docs`):** يبحث باستخدام `state.refined_question or state.question`.
2. **`answer` (`generate_answer`):** يولّد الإجابة من السياق ويرفع `attempts + 1`.
3. **`reflect` (`reflect_on_answer`):** يقيّم هل الإجابة كافية ومكتملة (`YES` $\leftarrow$ `verified=True`، وإلا `verified=False`).
4. **`refine` (`refine_query`):** يستقبل السؤال الأصلي والإجابة الناقصة، ويصوغ `refined_question` محسّنة تُمرر في الدورة التالية إلى `retrieve`.

---

## 3. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | التحدي في الإنتاج | المعالجة المطلوبة |
| :--- | :--- | :--- |
| **حشو الكلام في `refine_query`** | قد يرجع الـ `LLM` نصاً تمهيدياً مثل *"To improve your query, try..."* مما يفسد البحث الدلالي | توجيه النموذج لإرجاع **نص الاستعلام المحسّن فقط** (أو عبر `with_structured_output`) |
| **فقدان مقاطع المحاولة الأولى** | استبدال `retrieved_docs` بالكامل قد يضيع مقاطع مفيدة من المحاولة الأولى | دمج المقاطع الجديدة مع القديمة مع إزالة التكرار |
| **التكلفة والكمون** | كل دورة إضافية تضيف نداء استرجاع + توليد + نقد | فرض سقف صارم (`attempts >= 2`) |

---

## 4. الإسقاط على مشروعي `RepoMind` و`SofraAI` (`M4`)

- **في `RepoMind`:** إذا لم تكفِ نتائج البحث الأولى لتحديد كل الملفات المتأثرة بتعديل دالة، تصوغ عقدة `refine` استعلاماً أدق (مثل استهداف الاختبارات أو الـ `Callers`) وتدمج النتائج الجديدة مع السابقة.
- **في `SofraAI` (`M4`):** إذا فشل البحث في المنيو بسؤال غامض، نحسّن الاستعلام مرة واحدة أو نطلب توضيحاً من العميل ضمن سقف `3-Strike Guard`.

---

## 5. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **ما الفرق بين `Self-Reflection` العادي و`Iterative Retrieval With Self-Reflection`؟**
   - `Self-Reflection` العادي يركز على نقد وإعادة توليد الإجابة، بينما `Iterative Retrieval` يضيف عقدة `refine_query` لتعديل استعلام البحث نفسه وجلب سياق أفضل من المتجر المتجهي في المحاولة التالية.
2. **كيف تضمن ألا تتحول `refine_query` إلى نص حواري يضعف البحث في `FAISS`؟**
   - بإلزام النموذج بإرجاع سطر استعلام فقط أو استخدام `with_structured_output` بحقل `refined_query: str`.

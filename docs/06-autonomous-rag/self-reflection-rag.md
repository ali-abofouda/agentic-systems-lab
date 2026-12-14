# التأمل الذاتي في RAG (`Self-Reflection With RAG`)

> **المفهوم المحوري:** إضافة عقدة نقد ذاتي (`Self-Critic LLM`) بعد توليد الإجابة لفحص مدى اكتمالها ودقتها وملاءمتها للسؤال والسياق؛ فإذا لم تكن مرضية يعود الـ `Graph` للمحاولة مرة أخرى ضمن سقف محاولات محدد (`attempts`).

---

## 1. المشكلة الهندسية التي يحلها النمط

في خط الـ `RAG` التقليدي، بمجرد أن يصدر الـ `LLM` أول إجابة تُرسل فوراً للمستخدم، حتى لو كانت:
- ناقصة ولا تجيب عن كل أجزاء السؤال.
- غير دقيقة أو ضعيفة الارتباط بالسياق المسترجع.

يضيف **`Self-Reflection`** خطوة مراجعة ذاتية (`Reflector Node`) تقيّم الإجابة قبل اعتمادها.

---

## 2. مكونات التطبيق (`State`, `Nodes`, `Conditional Routing`)

### أ. حالة الـ `Graph` (`RAGReflectionState`)
```python
class RAGReflectionState(BaseModel):
    question: str
    retrieved_docs: list[Document] = Field(default_factory=list)
    answer: str = ""
    reflection: str = ""
    revised: bool = False
    attempts: int = 0
```
- **`reflection`:** نص تقييم الـ `Critic` (`YES` أو `NO` مع السبب).
- **`revised`:** متغير منطقي يحدد هل تحتاج الإجابة لمراجعة (`True`) أم هي مقبولة (`False`).
- **`attempts`:** عداد المحاولات لمنع الحلقات اللانهائية.

### ب. تدفق الرسم البياني (`Mermaid`)

```mermaid
flowchart LR
    START((START)) --> RET["retriever (retrieve_docs)"]
    RET --> RESP["responder (generate_answer, attempts + 1)"]
    RESP --> REFL["reflector (reflect_on_answer)"]
    REFL -->|Satisfied OR attempts >= max| DONE["done (finalize)"]
    REFL -->|Not satisfied & attempts < max| RET
    DONE --> END((END))
```

### ج. العقد الأربع
1. **`retriever` (`retrieve_docs`):** يسترجع المقاطع ذات الصلة من `FAISS`.
2. **`responder` (`generate_answer`):** يولّد الإجابة من السياق ويرفع عداد المحاولات (`attempts + 1`).
3. **`reflector` (`reflect_on_answer`):** يرسل السؤال + الإجابة (+ السياق) إلى الـ `LLM` ويطلب حكماً بصيغة `YES` أو `NO` مع الشرح، ثم يحدّث `reflection` و`revised`.
4. **`done` (`finalize`):** يعيد الحالة النهائية نحو `END`.

---

## 3. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | التحدي في التنفيذ الساذج | المعالجة الإنتاجية |
| :--- | :--- | :--- |
| **إعادة المحاولة العمياء (`Blind Retry`)** | العودة إلى `retriever` بنفس السؤال حرفياً ستعيد نفس المقاطع غالباً | تمرير ملاحظة النقد (`state.reflection`) إلى `responder` أو إعادة صياغة الاستعلام |
| **الحلقات اللانهائية** | ناقد متشدد قد يعيد `NO` باستمرار | فرض سقف صارم للمحاولات (`max_attempts=2`) |
| **التكلفة وزمن الاستجابة** | كل طلب يضيف نداء `LLM` إضافياً للنقد | استخدام نموذج خفيف وسريع لعقدة `reflector` أو تفعيلها للأسئلة الحساسة فقط |

---

## 4. الإسقاط على مشروعي `RepoMind` و`SofraAI` (`M4`)

- **في `RepoMind`:** يمكن لعقدة `reflector` مراجعة تقرير أثر التعديل للتحقق من أن كل ملف مذكور له تغطية اختبارات مذكورة أو ملاحظة فجوة صريحة.
- **في `SofraAI` (`M4`):** نتجنب تشغيل ناقد `LLM` إضافي على كل رسالة واتساب (حفاظاً على السرعة والتكلفة)، ونستبدله بفحص حتمي (`Deterministic Guardrails`: تطابق الأسعار، `SKU`، ومنطقة التوصيل مع قاعدة البيانات).

---

## 5. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **ما الفرق بين `grade_documents` في `Agentic RAG` وبين `Self-Reflection`؟**
   - `grade_documents` تفحص **جودة المستندات المسترجعة قبل التوليد**، بينما `Self-Reflection` تفحص **جودة الإجابة المولّدة بعد التوليد** (الاكتمال والدقة).
2. **ما الخطأ التصميمي الشائع عند ربط `reflector` مباشرة بـ `retriever`؟**
   - إذا لم يُعدّل الاستعلام أو لم يُمرَّر سبب الرفض (`state.reflection`) للـ `LLM` في المحاولة الثانية، سيكرر النظام نفس النتائج والأخطاء.
3. **كيف تمنع استنزاف التوكنز في حلقة `Self-Reflection`؟**
   - عبر عداد `attempts` داخل `State` بشرط خروج إجباري (`attempts >= max_attempts`).

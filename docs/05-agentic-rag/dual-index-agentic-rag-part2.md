# Agentic RAG متعدد الفهارس — الجزء الثاني: التقييم وإعادة الصياغة والتوليد (`Grade, Rewrite & Generate`)

> **المفهوم المحوري:** استكمال دورة `Agentic RAG` داخل `LangGraph` ببناء عقدة `agent` الموجهة، وبوابة فحص الجودة المهيكلة `grade_documents` (`with_structured_output`)، وعقدة إعادة صياغة السؤال `rewrite` عند ضعف النتائج، وعقدة التوليد النهائي `generate`.

---

## 1. المشكلة الهندسية التي يحلها النمط

بعد تجهيز فهرسي المتجهات (`LangGraph DB` و`LangChain DB`) في الجزء الأول، ما زال هناك تحديان في وقت التشغيل:
1. **ضمان جودة السياق قبل التوليد:** ماذا لو استرجعت أداة البحث مقاطع غير مرتبطة بالسؤال؟ تمريرها مباشرة إلى `generate` يؤدي إلى هلوسة أو إجابة ركيكة.
2. **تجنب الاسترجاع غير الضروري:** ماذا لو سأل المستخدم سؤالاً عاماً لا يخص أياً من الفهرسين (مثل: *"What is machine learning?"*)؟

الحل هو بناء **حلقة تحقق وتصحيح ذاتي (`Grade -> Rewrite`)** داخل `StateGraph`.

---

## 2. مكونات الرسم البياني الكامل (`State`, `Nodes`, `Conditional Edges`)

### أ. حالة الـ `Graph` (`AgentState`)
```python
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]
```
تتراكم فيها رسالة المستخدم، طلبات الأدوات، نتائج الاسترجاع (`ToolMessage`)، والاستفسارات المعاد صياغتها.

### ب. العقد والمسارات الشرطية (`Mermaid`)

```mermaid
flowchart LR
    START((START)) --> AGENT["agent (LLM + bind_tools)"]
    AGENT -->|tools_condition: tool_calls| RET["retrieve (ToolNode)"]
    AGENT -->|tools_condition: direct answer| END((END))
    RET --> GRADE{"grade_documents (with_structured_output)"}
    GRADE -->|binary_score == 'yes'| GEN["generate (Prompt + LLM + StrOutputParser)"]
    GRADE -->|binary_score == 'no'| REWRITE["rewrite (Refine Query)"]
    REWRITE --> AGENT
    GEN --> END
```

### ج. تفصيل العقد الأربع
1. **`agent(state)`:** يربط الـ `LLM` بأداتي الاسترجاع (`bind_tools(tools)`). يقرر إما استدعاء الفهرس المناسب (`LangGraph` أو `LangChain`)، أو الإجابة مباشرة والانتهاء (`END`).
2. **`retrieve` (`ToolNode(tools)`):** ينفذ أداة الاسترجاع المختارة ويعيد النصوص داخل `ToolMessage`.
3. **`grade_documents(state) -> Literal["generate", "rewrite"]`:**
   - يعرّف نموذج `Pydantic` ثنائي النتيجة: `Grade(binary_score: str)` (`'yes'` أو `'no'`).
   - يستخدم `llm.with_structured_output(Grade)` لتقييم صلة المستندات المسترجعة (`messages[-1].content`) بالسؤال (`question`).
   - إذا كانت `'yes'` يوجّه إلى `"generate"`، وإلا يوجّه إلى `"rewrite"`.
4. **`rewrite(state)`:** يعيد صياغة السؤال بناءً على النية الدلالية (`Semantic Intent`) ثم يعود عبر حافة ثابتة إلى `"agent"` لمحاولة استرجاع أدق.
5. **`generate(state)`:** يدمج السياق الموثّق مع السؤال عبر `PromptTemplate | llm | StrOutputParser()` ويولد الإجابة النهائية إلى `END`.

---

## 3. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | الخطر في الإنتاج | المعالجة المطلوبة |
| :--- | :--- | :--- |
| **حلقات إعادة الصياغة (`Rewrite Loops`)** | إذا كان السؤال غير موجود في أي فهرس، قد تستمر حلقة `retrieve -> grade('no') -> rewrite -> agent` حتى `recursion_limit` | إضافة عداد `rewrite_count` في `State` والانتقال إلى رد اعتذار آمن بعد محاولتين |
| **استخراج السؤال من `messages[0]`** | الاعتماد على `messages[0]` ينجح في الجلسة ذات السؤال الواحد فقط، ويفشل في المحادثات متعددة الجولات (`MemorySaver`) | استخراج **آخر `HumanMessage`** في `State` بدلاً من الفهرس `0` |
| **زمن فحص الجودة (`Grading Latency`)** | كل استرجاع يضيف نداء `LLM` إضافياً للفحص (`grade_documents`) | استخدام نموذج سريع وخفيف (مثل `20B` / `Flash`) لعقدة الـ `Grader` |

---

## 4. الإسقاط على مشروع `SofraAI` (`M4`) و`RepoMind`

- **في `SofraAI` (`M4`):** عقدة `grade_documents` تضمن ألا يجيب البوت عن صنف غير موجود في منيو المطعم؛ وإذا فشل البحث مرتين في إيجاد الصنف (`rewrite_count >= 2`)، يفعّل البوت `3-Strike Guard` أو يطلب توضيحاً من العميل بدلاً من التخمين.
- **في `RepoMind`:** تُستخدم نفس البنية لتقييم هل السياق المسترجع من `AST Code Index` يكفي لتتبع أثر التعديل، وإلا يعيد الوكيل صياغة البحث نحو `find_symbol_references` أو `docs_tests_index`.

---

## 5. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **لماذا نستخدم `with_structured_output` في عقدة `grade_documents`؟**
   - لإلزام الـ `LLM` بإرجاع مخرج مهيكل حتمي (`binary_score: 'yes' | 'no'`) بدلاً من تحليل نص حر قد يتغير تنسيقه ويكسر التوجيه الشرطي.
2. **ما الخطأ الشائع عند استخدام `messages[0]` في عقد `grade_documents` و`rewrite`؟**
   - في المحادثات متعددة الجولات (`Multi-Turn with Memory`)، `messages[0]` يمثل رسالة المستخدم الأولى القديمة وليس سؤاله الحالي؛ لذا يجب البحث عكسياً عن أحدث `HumanMessage`.
3. **كيف تمنع حلقة `rewrite -> agent` من استنزاف التوكنز؟**
   - بإضافة حقل `rewrite_count` في `State` وتقييده بحد أقصى (مثلاً `2`) قبل التحول إلى مسار `Fallback`.

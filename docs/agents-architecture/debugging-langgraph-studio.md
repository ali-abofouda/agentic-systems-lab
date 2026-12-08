# التنقيح والتتبع عبر LangGraph Studio وLangSmith (`Debugging With LangGraph Studio And LangSmith`)

> **المفهوم المحوري:** تشغيل الـ `StateGraph` محلياً عبر `langgraph dev` وملف `langgraph.json` لعرضه بصرياً داخل `LangGraph Studio`، مع إمكانية الإيقاف المؤقت (`Interrupt`) وتعديل الحالة والتفرع (`Edit & Fork`) أثناء التنفيذ.

---

## 1. المشكلة الهندسية التي يحلها النمط

عندما تكبر الرسوم البيانية (`ReAct` أو `Multi-Agent`)، يصبح التنقيح عبر `print()` بطيئاً وغير كافٍ لأنك تحتاج إلى:
1. رؤية مسار التنفيذ الفعلي بصرياً (`START -> agent -> tools -> agent -> END`).
2. إيقاف الـ `Graph` مؤقتاً قبل أو بعد عقدة معينة (`Interrupt / Continue`) لفحص `State` والمدخلات.
3. **تعديل الحالة أثناء التشغيل (`Time-Travel / Fork`)** — مثلاً تغيير معاملات أداة أو تعديل رسالة المستخدم ثم إعادة التشغيل من تلك النقطة دون إعادة المحادثة من البداية.

---

## 2. مكونات التشغيل المحلي (`langgraph.json` + `langgraph-cli`)

### أ. تجهيز ملف الوكيل (`studio_agent.py`)
يشترط `LangGraph Studio` أن يصدّر ملف البايثون متغيراً يحتوي على **الـ `Graph` المجمع (`compiled graph`)**، مثل:

```python
agent = make_tool_agent_graph()
```

### ب. ملف التهيئة `langgraph.json`
يوضع بجانب ملف الوكيل ليربط `LangGraph CLI` بالرسم البياني وملف البيئة:

```json
{
  "dependencies": ["."],
  "graphs": {
    "tool_agent": "./studio_agent.py:agent"
  },
  "env": "../../.env"
}
```

- **`dependencies`:** مسارات الحزم المحلية المطلوبة لتشغيل الوكيل (`"."` يعني المجلد الحالي).
- **`graphs`:** يربط اسم الوكيل (يظهر في واجهة `Studio`) بمسار الملف واسم متغير الـ `Graph` المجمع (`file.py:variable`).
- **`env`:** المسار النسبي لملف `.env` الذي يحتوي مفاتيح المزود (`GROQ_API_KEY`) ومفتاح `LANGSMITH_API_KEY`.

### ج. التثبيت والتشغيل
```powershell
pip install "langgraph-cli[inmem]"
langgraph dev
```
يقوم الأمر `langgraph dev` بتشغيل خادم `API` محلي مع `Hot-Reloading` وفتح واجهة **`LangGraph Studio`** على `smith.langchain.com` متصلة مباشرة بالرسم البياني المحلي.

---

## 3. دورة التنقيح داخل `LangGraph Studio` (`Mermaid`)

```mermaid
flowchart LR
    DEV["langgraph dev (Local API)"] --> STUDIO["LangGraph Studio Canvas"]
    STUDIO -->|Submit Input| PAUSE["Interrupt / Step-by-Step"]
    PAUSE -->|Continue| RUN["Execute Next Node"]
    PAUSE -->|Edit State & Fork| FORK["Re-run From Checkpoint"]
    RUN --> TRACE["LangSmith Traces"]
```

### أهم قدرات `LangGraph Studio`
1. **التمثيل البصري الحي:** عرض العقد والحواف ومسار الانتقال المضيء أثناء التنفيذ.
2. **نقاط التوقف (`Interrupts`):** إيقاف التنفيذ قبل/بعد أي عقدة والضغط على `Continue` لمتابعة الخطوة التالية.
3. **التعديل والتفرع (`Edit & Fork`):** تعديل نص الرسالة أو معاملات `tool_calls` (مثلاً تغيير `a=10, b=10` إلى `a=20, b=10`) وعمل `Fork` لاختبار السلوك البديل فوراً.
4. **التحديث الفوري (`Hot Reload`):** عند حفظ تعديل في ملف `.py`، يعاد تحميل الـ `Graph` تلقائياً في `Studio`.

---

## 4. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | بيئة التطوير (`langgraph dev`) | بيئة الإنتاج (`Production`) |
| :--- | :--- | :--- |
| **الغرض** | التنقيح البصري السريع، اختبار الـ `Prompts`، وفحص الـ `Checkpoints` | تشغيل خدمة موثوقة تحت ضغط حقيقي |
| **التخزين (`Checkpointer`)** | `inmem` مؤقت للتجربة المحلية | `PostgresSaver` دائم ومتحمل للأعطال |
| **المراقبة (`Observability`)** | التفاعل اليدوي داخل `Studio` | تتبع آلي عبر `LangSmith` مع تنبيهات وتقييمات (`Offline/Online Evals`) |

---

## 5. الإسقاط على مشروع `SofraAI` (`M4`)

- **اختبار البوابات الـ 7 بصرياً:** عبر `langgraph.json` و`langgraph dev` يمكن رؤية انتقال الطلب عبر `Router Enum -> Menu RAG -> Cart FSM -> Zone Gate` خطوة بخطوة.
- **اختبار `Human Takeover`:** نقاط التوقف (`Interrupt`) في `LangGraph` هي الآلية الأساسية لإيقاف الوكيل مؤقتاً عند تفعيل `3-Strike Guard` وتسليم المحادثة للموظف البشري ثم استئنافها (`Resume`).
- **إعادة تمثيل الأخطاء (`Forking`):** عند حدوث خطأ في استخراج صنف أو سعر من رسالة عميل، يمكن فتح الـ `Trace` وتجربة تعديل الـ `Prompt` عبر `Fork` دون إعادة المحادثة من الصفر.

---

## 6. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **ما دور ملف `langgraph.json`؟**
   - هو ملف التهيئة الذي يحدد للـ `LangGraph CLI / Studio / Agent Server` أين يجد الاعتماديات (`dependencies`)، ومتغير الـ `Graph` المجمّع (`graphs`)، وملف متغيرات البيئة (`env`).
2. **ما الفرق بين `LangSmith Tracing` و`LangGraph Studio`؟**
   - `LangSmith Tracing` يسجل ويعرض مسارات التنفيذ والزمن والتكلفة بعد/أثناء التشغيل، بينما `LangGraph Studio` يوفر لوحة تفاعلية بصرية لتشغيل الـ `Graph` خطوة بخطوة، إيقافه (`Interrupt`)، وتعديل حالته وعمل `Fork` أثناء التطوير.
3. **ما أهمية ميزة `Fork / Time-Travel` عند تطوير الوكلاء؟**
   - تسمح بالعودة إلى نقطة حفظ (`Checkpoint`) سابقة وتعديل المدخلات أو مخرجات الأدوات لإعادة الاختبار فوراً دون تكرار الخطوات السابقة أو دفع تكلفتها مجدداً.

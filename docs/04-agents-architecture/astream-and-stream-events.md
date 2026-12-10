# البث المتدفق غير المتزامن والأحداث (`Streaming Using astream and astream_events`)

> **المفهوم المحوري:** الانتقال من البث على مستوى العقدة (`stream`) إلى بث التوكنز كلمة بكلمة والأحداث التفصيلية أثناء التنفيذ باستخدام `astream_events(..., version="v2")`.

---

## 1. المشكلة الهندسية التي يحلها النمط

في أوضاع `stream_mode="updates"` و`stream_mode="values"`، لا يصل أي `chunk` إلا **بعد انتهاء العقدة بالكامل**. لكن في تطبيقات الدردشة الحقيقية:
1. نحتاج عرض رد الـ `LLM` **توكن بتوكن (`Token-by-Token`)** فور توليده لتقليل زمن الانتظار المحسوس.
2. نحتاج مراقبة الأحداث الدقيقة داخل الـ `Graph` (متى بدأ النموذج، متى انتهت السلسلة، ومن أي عقدة خرج كل حدث).

---

## 2. كيف يعمل `astream_events(..., version="v2")`؟

دالة `astream_events` هي دالة غير متزامنة (`Async Generator`) تُستخدم مع `async for event in ...` وتُعيد قاموساً (`dict`) لكل حدث داخلي:

### أهم مفاتيح قاموس الحدث (`Event Dictionary`)

| المفتاح | الوظيفة | أمثلة على القيم |
| :--- | :--- | :--- |
| `event` | نوع الحدث المنبعث | `on_chain_start`, `on_chat_model_start`, `on_chat_model_stream`, `on_chat_model_end`, `on_chain_end` |
| `name` | اسم المكون أو السلسلة | `RunnableSequence`, `ChatGroq`, `superbot` |
| `metadata` | بيانات وصفية تحدد مصدر الحدث | `metadata["langgraph_node"]` يحدد اسم العقدة داخل `LangGraph` |
| `data` | حمولة الحدث الفعلية | `data["chunk"]` (`AIMessageChunk` أثناء `on_chat_model_stream`)، أو `input` / `output` |

### فلترة الأحداث لبث التوكنز فقط

```python
async for event in graph.astream_events(
    {"messages": [HumanMessage(content="...")]},
    config={"configurable": {"thread_id": "user-1"}},
    version="v2",
):
    if event["event"] == "on_chat_model_stream":
        token = event["data"]["chunk"].content
        if token:
            print(token, end="", flush=True)
```

---

## 3. تسلسل الأحداث أثناء التنفيذ (`Mermaid`)

```mermaid
sequenceDiagram
    participant App as Async App (FastAPI / Notebook)
    participant LG as LangGraph (astream_events v2)
    participant LLM as Chat Model

    App->>LG: async for event in graph.astream_events(..., version="v2")
    LG-->>App: event="on_chain_start" (START)
    LG->>LLM: Invoke model
    LG-->>App: event="on_chat_model_start" (langgraph_node="superbot")
    loop Token Generation
        LLM-->>LG: AIMessageChunk ("Hello")
        LG-->>App: event="on_chat_model_stream" (data.chunk="Hello")
    end
    LG-->>App: event="on_chat_model_end"
    LG-->>App: event="on_chain_end" (Final output)
```

---

## 4. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | التحدي في الإنتاج | المعالجة المطلوبة |
| :--- | :--- | :--- |
| **كثافة الأحداث (`Event Noise`)** | `astream_events` تصدر عشرات الأحداث الداخلية لكل طلب (`start/stream/end` لكل مكون) | عدم تمرير كل الأحداث للشبكة؛ فلترتها في الـ Backend على `on_chat_model_stream` أو أحداث محددة فقط |
| **تسريب مخرجات عقد داخلية** | في الرسوم البيانية متعددة العقد (`Router -> LLM`)، بث كل `on_chat_model_stream` قد يطبع قرار الـ `Router` للمستخدم! | التحقق من `event["metadata"].get("langgraph_node") == "response_node"` قبل إرسال التوكن للمستخدم |
| **تحديد الإصدار (`version="v2"`)** | الاعتماد على بنية الأحداث القديمة يسبب اختلافات في أسماء الحقول | الالتزام الصارم بـ `version="v2"` المعتمدة في `LangChain / LangGraph` الحديث |

---

## 5. الإسقاط على مشروع `SofraAI` (`M4`)

- **في محاكي الواتساب والـ `Dashboard`:** عند استخدام `astream_events(..., version="v2")`، نفلتر الأحداث بشرط `event["metadata"].get("langgraph_node")` حتى نعرض للمستخدم التوكنز القادمة من **عقدة صياغة الرد النهائي فقط**، ولا نسرّب مخرجات عقدة `Router Enum` أو مخرجات استخراج الـ `JSON` الأولية.
- **مراقبة الأداء:** أحداث `on_chain_start` و`on_chain_end` تسمح بقياس زمن كل عقدة بدقة داخل `FastAPI` قبل إرسال الرد النهائي للواتساب.

---

## 6. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **كيف تبث مخرجات الـ `LLM` كلمة بكلمة في `LangGraph`؟**
   - باستخدام `graph.astream_events(..., version="v2")` والتقاط الحدث `event["event"] == "on_chat_model_stream"` لقراءة `event["data"]["chunk"].content`.
2. **كيف تمنع بث توكنز عقدة `Router` أو عقدة داخلية إلى واجهة المستخدم عند استخدام `astream_events`؟**
   - عبر فحص `event["metadata"].get("langgraph_node")` والسماح بالبث فقط عندما يطابق اسم العقدة المخصصة للرد النهائي على المستخدم.
3. **لماذا نمرر `version="v2"` في `astream_events`؟**
   - لضمان استخدام الصيغة القياسية الموحدة والمستقرة لبنية الأحداث (`event`, `name`, `metadata`, `data`) في `LangChain` و`LangGraph`.

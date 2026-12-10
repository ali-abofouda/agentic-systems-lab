# التطبيق العملي لمعمارية ReAct Agent (`ReAct Agent Architecture Implementation`)

> **المفهوم المحوري:** تحويل مخطط `ReAct` النظري إلى `StateGraph` فعلي في `LangGraph` يربط بين أدوات جاهزة (`ArXiv`, `Wikipedia`, `Tavily`) وأدوات مخصصة موثقة بـ `Docstrings` مع تفعيل التتبع عبر `LangSmith`.

---

## 1. المشكلة الهندسية التي يحلها التطبيق

عند بناء وكيل عملي، لا يكفي أن يمتلك الـ `LLM` قدرة استدعاء أداة واحدة؛ بل نحتاج إلى:
1. **دمج أدوات غير متجانسة (`Heterogeneous Tools`):** أدوات بحث خارجية جاهزة (`ArXiv`, `Wikipedia`, `Tavily`) مع دوال منطقية مخصصة (`add`, `multiply`, `divide`).
2. **ترجمة الدوال البرمجية إلى واجهة يفهمها الـ `LLM`:** عبر `Type Hints` و`Docstrings` التي يقرأها `bind_tools()` ويحوّلها إلى `JSON Schema`.
3. **إدارة تراكم المحادثة (`State Reduction`):** حفظ تسلسل الرسائل (`HumanMessage`, `AIMessage`, `ToolMessage`) داخل `State` دون فقدان السياق بين دورات الحلقة.
4. **مراقبة وتتبع خطوات التفكير (`Observability`):** تسجيل كل دورة `Reason -> Act -> Observe` في `LangSmith` لاكتشاف الأخطاء وقياس زمن الاستجابة واستهلاك التوكنز.

---

## 2. مكونات التنفيذ (`State`, `Nodes`, `Edges`, `Tools`)

### أ. تعريف الأدوات (`Tools Definition` و`bind_tools`)
- **الأدوات الجاهزة (`Built-in Community Tools`):**
  - `ArxivQueryRun` مع `ArxivAPIWrapper(top_k_results=2, doc_content_chars_max=500)` للبحث في الأوراق البحثية.
  - `WikipediaQueryRun` مع `WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=500)` للمعلومات الموسوعية.
  - `TavilySearchResults` للبحث اللحظي في الويب والأخبار الحديثة.
- **الأدوات المخصصة (`Custom Tools`):** دوال Python عادية (`add`, `multiply`, `divide`) مزودة بـ:
  - `Type Hints` (`a: int, b: int -> int`): تحدد أنواع المدخلات والمخرجات بدقة.
  - `Docstring`: الوصف النصي الذي يعتمد عليه الـ `LLM` لاختيار الأداة المناسبة وتمرير المعاملات الصحيحة.
- **الربط (`Binding`):** عبر `llm_with_tools = llm.bind_tools(tools)`. عند استدعاء الـ `LLM` بسؤال يحتاج أداة، يعود `AIMessage` بمحتوى نصي فارغ (`content=""`) وقائمة `tool_calls` تحتوي اسم الأداة والمعاملات.

### ب. مخطط الحالة (`State Schema`)

```python
class State(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
```

يعتمد على `add_messages` كـ `Reducer` يضيف كل رسالة جديدة (`AIMessage` أو `ToolMessage`) إلى قائمة الرسائل الحالية بدلاً من استبدالها، مما يحفظ سياق الملاحظة (`Observe`) في الدورة التالية.

### ج. العقد والحواف (`Nodes & Edges`)

```mermaid
flowchart LR
    START((START)) --> LLM["tool_calling_llm"]
    LLM -->|tools_condition: tool_calls present| TOOLS["ToolNode(tools)"]
    LLM -->|tools_condition: no tool_calls| END((END))
    TOOLS -->|ReAct Loop Edge| LLM
```

- **`tool_calling_llm`:** يستدعي `llm_with_tools.invoke(state["messages"])` ويعيد `{"messages": [response]}`.
- **`ToolNode(tools)`:** ينفذ الأداة المطلوبة في `tool_calls` تلقائياً ويعيد النتيجة في `ToolMessage`.
- **حافة التوجيه الشرطية (`tools_condition`):** تفحص آخر رسالة؛ إن احتوت على `tool_calls` توجّه إلى `"tools"`، وإلا تنهي المسار إلى `END`.
- **حافة الحلقة (`add_edge("tools", "tool_calling_llm")`):** هي السطر الحاسم الذي يحول البوت إلى `ReAct Agent` عبر إرجاع مخرجات الأداة إلى الـ `LLM`.

---

## 3. التتبع عبر `LangSmith`

لتتبع كل دورة تنفيذ (`Trace`) داخل `LangSmith`، تُضبط متغيرات البيئة التالية في `.env`:
- `LANGCHAIN_TRACING_V2=true` (أو `LANGSMITH_TRACING=true`)
- `LANGCHAIN_API_KEY` (أو `LANGSMITH_API_KEY`)
- `LANGCHAIN_PROJECT` (لتجميع التشغيلات تحت اسم مشروع محدد مثل `agentic-systems-lab`)

يفيد ذلك في فحص: ترتيب استدعاء الأدوات، المعاملات الممررة، زمن كل عقدة، والتكلفة الإجمالية للطلب المركب.

---

## 4. مقايضات الإنتاج (`Production Trade-offs`)

| الجانب | التحدي في التنفيذ العملي | التوصية الهندسية |
| :--- | :--- | :--- |
| **حجم مخرجات الأدوات** | أدوات البحث قد تعيد نصوصاً ضخمة تستنزف الـ `Context Window` | تحديد `doc_content_chars_max` و`top_k_results` بصرامة |
| **جودة `Docstrings`** | وصف غامض للدالة يؤدي إلى اختيار أداة خاطئة أو تمرير معاملات ناقصة | كتابة `Docstrings` دقيقة توضح الغرض، نوع المعاملات، والقيود |
| **تزامن الأدوات (`Parallel Tool Calls`)** | في الطلبات المركبة قد يصدر الـ `LLM` عدة `tool_calls` في خطوة واحدة أو متتابعة | التأكد من أن الأدوات مستقلة وآمنة (`Idempotent`) عند التنفيذ |
| **الاعتماد على نموذج واحد** | تغيّر النماذج أو توقف المزود (`Rate Limits`) | فصل تهيئة الـ `LLM` مع آلية `Failover` (مثل `ChatGroq` ثم `ChatGoogleGenerativeAI`) |

---

## 5. الإسقاط على مشروع `SofraAI` (`M4`)

- **صياغة `Docstrings` لأدوات المطعم:** دقة اختيار الـ `LLM` لأدوات مثل `search_menu_items` أو `check_delivery_zone` تعتمد مباشرة على وضوح الـ `Docstring` والـ `Type Hints` (مثل تحديد أن `tenant_id` يُحقن من السياق وليس من كلام العميل).
- **فصل الأدوات الحتمية:** مثلما فصلنا `add` و`multiply` كأدوات برمجية بدلاً من ترك الحساب للـ `LLM`، نطبق مبدأ `Zero LLM Math` في `SofraAI` عبر أدوات حتمية لحساب إجمالي السلة والضرائب والتوصيل.
- **مراقبة `LangSmith`:** ضرورية في `M4` لتتبع أسباب تفعيل `3-Strike Guard` ومعرفة أي أداة تسببت في فشل أو تأخير الرد.

---

## 6. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **لماذا تُعد `Docstrings` و`Type Hints` جزءاً أساسياً من هندسة الـ `Prompt` عند استخدام `bind_tools`؟**
   - لأن `bind_tools` يحول توقيع الدالة والـ `Docstring` إلى `JSON Schema` يُحقن في تعريف الأدوات المرسل للـ `LLM`؛ أي غموض في الوصف ينعكس مباشرة كأخطاء في اختيار الأداة أو قيم المعاملات.
2. **ما وظيفة `add_messages` في `State` داخل `LangGraph`؟**
   - هو `Reducer` يدمج الرسائل الجديدة مع القائمة الحالية في الـ `State` بدلاً من استبدالها، ويضمن بقاء تسلسل `HumanMessage -> AIMessage (tool_calls) -> ToolMessage -> AIMessage` سليماً ليفهم الـ `LLM` سياق الخطوات السابقة.

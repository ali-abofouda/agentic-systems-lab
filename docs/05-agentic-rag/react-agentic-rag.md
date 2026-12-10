# تطبيق Agentic RAG باستخدام ReAct و`create_react_agent` (`ReAct Agentic RAG`)

> **المفهوم المحوري:** تحويل الـ `Retriever` من عقدة ثابتة في مسار خطي إلى **أداة (`Tool`)** بجانب أدوات أخرى (مثل `Wikipedia`)، وتغليف حلقة `ReAct` كاملة عبر `create_react_agent` ليقرر الوكيل ذاتياً متى وأي مصدر يستعلم منه.

---

## 1. المشكلة الهندسية التي يحلها النمط

في `Basic RAG in LangGraph` (`retriever -> responder`)، كان كل سؤال يمر إجبارياً بقاعدة المتجهات حتى لو كان السؤال:
- يحتاج معرفة خارجية غير موجودة في قاعدة البيانات (مثل تعريف عام من `Wikipedia`).
- أو مركباً يجمع بين معلومة داخلية (من مقالة في `FAISS`) ومعلومة خارجية (من `Wikipedia`).

لحل ذلك، نجعل الـ `LLM` هو **العقل المقرر (`Brain`)** ونمنحه أدوات متعددة (`Retrieval Tool` + `Wikipedia Tool`) ليختار بينها ديناميكياً.

---

## 2. كيف يعمل `ReAct Agentic RAG`؟

### أ. تغليف الـ `Retriever` كأداة (`Tool`)
نحوّل دالة البحث في `FAISS` إلى أداة رسمية عبر `Tool(name, description, func)`:
- **`name`:** اسم واضح مثل `rag_retriever`.
- **`description`:** وصف دقيق يخبر الـ `LLM` متى يستخدم هذه الأداة (مثلاً: *"Fetch knowledge base details about autonomous agents and LLM agent loops"*).
- **`func`:** الدالة التي تستدعي `retriever.invoke(query)` وتعيد النصوص المدمجة.

وبجانبها نربط أداة ثانية مثل `WikipediaQueryRun` للمعرفة العامة.

### ب. بناء الوكيل الجاهز (`create_react_agent`) وتضمينه داخل `StateGraph`
بدلاً من بناء حلقة `agent -> ToolNode -> agent` يدوياً كل مرة، يوفر `LangGraph` دالة `create_react_agent(llm, tools)` التي تُنشئ رسماً بيانياً فرعياً (`Compiled Subgraph`) جاهزاً يضم حلقة `ReAct` كاملة (`Think -> Act -> Observe -> Final Answer`).

كما يمكننا وضع هذا الـ `react_node` نفسه كعقدة واحدة داخل `StateGraph` أكبر:

```mermaid
flowchart LR
    START((START)) --> REACT["react_agent Node (create_react_agent)"]
    REACT --> END((END))

    subgraph Inside ["Inside create_react_agent Subgraph"]
        direction LR
        LLM["agent (LLM)"] -->|tool_calls| TN["tools (ToolNode)"]
        TN -->|Observe| LLM
    end
```

---

## 3. تتبع الاستعلام المركب (`Compound Query Trace`)

عند إرسال سؤال مركب:
*"What is the concept of an agent loop in autonomous agents, and how does Wikipedia describe autonomous agents?"*

1. **`Think & Act`:** يلاحظ الوكيل أن الجزء الأول يخص مفهوماً متخصصاً في قاعدة المعرفة، والجزء الثاني يطلب تعريف `Wikipedia`.
2. **`Retrieve`:** يستدعي `rag_retriever` للجزء الأول و`wikipedia` للجزء الثاني.
3. **`Observe`:** يقرأ نتيجتي الأداتين داخل `ToolMessage`.
4. **`Final Answer`:** يدمج المعلومتين في إجابة واحدة منظمة ويتجه إلى `END`.

---

## 4. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | الأثر في الإنتاج | المعالجة المطلوبة |
| :--- | :--- | :--- |
| **`create_react_agent` مقابل `StateGraph` اليدوي** | `create_react_agent` سريعة ونظيفة، لكنها تعطي تحكماً أقل في الشروط المخصصة بين العقد | استخدام `create_react_agent` للوكلاء البسيطين، و`StateGraph` اليدوي عند الحاجة لبوابات حتمية (`Constrained FSM`) |
| **تضارب توصيف الأدوات (`Tool Overlap`)** | إذا تشابه وصف `rag_retriever` و`wikipedia` قد يختار الوكيل المصدر الخطأ | كتابة حدود واضحة في `description` (متى تستخدم القاعدة الداخلية ومتى البحث الخارجي) |
| **الأدوات المفتوحة (`Open Search`)** | إعطاء الوكيل أداة `Wikipedia` أو ويب مفتوح قد يخرجه عن نطاق المنتج | تقييد الأدوات في أنظمة الشركات بمصادر المعرفة المعتمدة فقط |

---

## 5. الإسقاط على مشروع `SofraAI` (`M4`)

- **تعدد أدوات الاسترجاع الداخلية:** نغلف البحث في المنيو (`menu_rag_tool`) والبحث في سياسات المطعم (`policy_rag_tool`) كأدوات منفصلة بـ `Docstrings` صارمة، **ولا نعطي الوكيل أي أداة ويب مفتوحة أو `Wikipedia`**.
- **متى ندمج `ReAct` مع `StateGraph` أكبر؟** تماماً كما رأينا هنا بتضمين `react_node` داخل `StateGraph`: يمكن حصر الوكيل في عقدة استكشاف المنيو فقط، بينما تبقى عقد التوجيه (`Router`) والسلة (`Cart FSM`) والتأكيد تحت تحكم `StateGraph` حتمي.

---

## 6. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **ما فائدة `create_react_agent` في `LangGraph` ومتى تتجنبها؟**
   - تختصر بناء حلقة `agent <-> ToolNode` القياسية وتُرجع `Compiled Graph` يمكن استخدامه مباشرة أو كعقدة فرعية (`Subgraph`) داخل `StateGraph` أكبر. نتجنبها عندما نحتاج تخصيصاً دقيقاً للـ `State` أو إضافة عقد تحقق (`CRAG Grader`) أو بوابات حتمية بين استدعاء الأداة والعودة للـ `LLM`.
2. **كيف تجعل الـ `Agent` يفرق بين قاعدة المعرفة الداخلية (`FAISS`) والبحث الخارجي (`Wikipedia`)؟**
   - عبر دقة `name` و`description` في كل `Tool` (بالإضافة للـ `System Prompt`)، لأن الـ `LLM` يعتمد عليها لاختيار الأداة المناسبة عند كل جزء من السؤال.

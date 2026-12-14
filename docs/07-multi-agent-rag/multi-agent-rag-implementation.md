# بناء شبكة الوكلاء المتعددة مع RAG (`Multi-Agent Network With RAG Implementation`)

> **المفهوم المحوري:** يتم تحويل التصميم النظري لشبكة الوكلاء المتعددة إلى تطبيق عملي في `LangGraph` باستخدام `MessagesState` وكائن التوجيه `Command`، بحيث يُنفَّذ كل وكيل كـ `ReAct Agent` مستقل بأدواته الخاصة، ويتحكم الوكلاء ديناميكياً في مسار الانتقال (`goto`) أو التوقف (`END`) عبر إشارة `FINAL ANSWER`.

---

## 1. المشكلة الهندسية التي يعالجها التطبيق

عند بناء عدة وكلاء مستقلين داخل رسم بياني واحد (`StateGraph`)، تظهر ثلاث تحديات تنفيذية لا يغطيها الوكيل الفردي:
1. **تغليف الاسترجاع الداخلي كأداة قابلة لإعادة الاستخدام:** تحويل مستندات محلية (`internal_docs.txt`) إلى `Vector Store` ثم تغليفها بدالة مصنع (`make_retrieval_tool_from_text`) يتيح للوكيل استدعاء قاعدة المعرفة الداخلية جنباً إلى جنب مع البحث الخارجي (`Tavily`).
2. **التحكم الديناميكي بالانتقال والتحديث في خطوة واحدة (`Command`):** بدلاً من فصل منطق تحديث الحالة (`State Update`) عن دوال التوجيه الشرطي (`Conditional Edges`)، يوفر `Command(update=..., goto=...)` آلية مباشرة ليحدّد كل وكيل وجهته التالية بناءً على ناتج التنفيذ.
3. **توافق سجل الرسائل بين مزودي النماذج (`Cross-Provider Message Handoff`):** بعض مزودي الـ `LLM` لا يقبلون أن تنتهي قائمة الرسائل المُدخلة بـ `AIMessage` صادر من وكيل سابق؛ لذا يُعاد تغليف الرسالة الأخيرة كـ `HumanMessage` مُسمّى (`name="researcher"` أو `name="blog_generator"`) قبل تسليمها للوكيل التالي.

---

## 2. مكونات التطبيق (`State`, `Tools`, `Nodes`, `Routing`)

### أ. حالة الرسم البياني (`MessagesState`)
يعتمد الرسم البياني على `MessagesState` الذي يحفظ سجل المحادثة المتراكم (`messages`) بين الوكلاء والأدوات، ويُمرَّر كحالة مشتركة (`Shared State`) بين `research_node` و`blog_node`.

### ب. مصنع أداة الاسترجاع الداخلي (`make_retrieval_tool_from_text`)
تنشئ هذه الدالة أداة بحث محلية عبر الخطوات التالية:
1. قراءة الملف النصي عبر `TextLoader`.
2. تقسيم النص بمقسم متكرر (`RecursiveCharacterTextSplitter`).
3. فهرسة المقاطع محلياً باستخدام `FastEmbedEmbeddings` (`BAAI/bge-small-en-v1.5`) و`FAISS`.
4. تغليف `retriever.invoke(query)` داخل `@tool` باسم ووصف واضحين (`internal_research_notes`) ليفهم الـ `LLM` متى يستعلم من الملاحظات الداخلية ومتى يلجأ إلى `Tavily` (`tavily_tool`).

### ج. دالة التوجيه وإشارة الإنهاء (`make_system_prompt` و`get_next_node`)
- **`make_system_prompt(suffix)`:** يوحّد التعليمات الأساسية للتعاون بين الوكلاء: استخدام الأدوات للتقدم في الحل، تمرير العمل للزميل عند الحاجة، وعدم وضع البادئة `FINAL ANSWER` إلا عند اكتمال المخرج النهائي للمستخدم.
- **`get_next_node(last_message, goto)`:** يفحص محتوى الرسالة الأخيرة:
  ```python
  if "FINAL ANSWER" in str(last_message.content):
      return END
  return goto
  ```

### د. العقد والوكلاء (`research_node` و`blog_node`) و`Command`
- **`research_agent` و`research_node`:**
  - `research_agent` مبني بـ `create_react_agent` ومربوط بأداتين: `[internal_tool, tavily_tool]`.
  - تُعرَّف العقدة بتلميح نوع صريح `Command[Literal["blog_generator", END]]` ليعرف `LangGraph` الوجهات الممكنة أثناء بناء الرسم البياني والتحقق منه.
  - تستدعي العقدة `research_agent.invoke(state)`، ثم تغلّف الرسالة الأخيرة في `HumanMessage(content=..., name="researcher")` وتعيد `Command(update={"messages": ...}, goto=goto)`.
- **`blog_agent` و`blog_node`:**
  - `blog_agent` مبني بـ `create_react_agent` (مع خيار إبقاء `tools=[]` للتركيز على الصياغة، أو تمرير أداة خارجية مثل `tavily_tool` عند الحاجة).
  - تُعرَّف العقدة بتلميح `Command[Literal["researcher", END]]`؛ فإذا اكتملت المقالة وبدأت بـ `FINAL ANSWER` ينتقل التدفق إلى `END`، وإذا احتاج الكاتب معلومات إضافية يعود `goto` إلى `"researcher"`.

### هـ. مخطط الرسم البياني (`Mermaid`)

```mermaid
flowchart LR
    START((START)) --> RES["researcher (research_node)"]
    RES -->|Command goto blog_generator| BLOG["blog_generator (blog_node)"]
    BLOG -->|Command goto researcher: needs more info| RES
    RES -->|Command goto END: FINAL ANSWER| END((END))
    BLOG -->|Command goto END: FINAL ANSWER| END
```

---

## 3. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | الأثر في الإنتاج | المعالجة المطلوبة |
| :--- | :--- | :--- |
| **التوجيه النصي بـ `FINAL ANSWER`** | الاعتماد على وجود نص صريح داخل المحتوى قد يتعطل إذا نسي الـ `LLM` كتابته أو كتبه الباحث قبل أوانه | منع `researcher` صراحةً من استخدام `FINAL ANSWER` في الـ `Prompt`، أو استبدال الشرط النصي بـ `Structured Output` في الإنتاج |
| **إعادة تغليف `HumanMessage`** | يحل رفض بعض المزودين لانتهاء الرسائل بـ `AIMessage`، لكنه قد يخلط في الـ `Context` بين طلب المستخدم الأصلي ومخرجات الوكلاء | استخدام حقل `name` بوضوح (`researcher` / `blog_generator`) أو عزل ملخصات العمل في حقول حالة مخصصة |
| **تراكم `tool_calls` في `MessagesState`** | عند تمرير رسائل `ToolMessage` من وكيل لديه أدوات إلى وكيل لديه `tools=[]`، قد ترفض بعض واجهات النماذج الرسائل الوسيطة | تمرير رسالة التسليم النهائية فقط `[handoff_message]` عند الانتقال بين وكلاء مختلفين في الأدوات، أو ضبط قائمة الرسائل المنقولة |
| **الاعتماد على `recursion_limit`** | الحلقة الثنائية بين `researcher` و`blog_generator` قد تتكرر إذا لم يقتنع الكاتب بجودة البحث | تمرير `{"recursion_limit": 10}` عند الـ `invoke` ومراقبة عدد الجولات |

---

## 4. الإسقاط على مشروعي `RepoMind` و`SofraAI` (`M4`)

- **في `RepoMind` (`D:\Code\ai-ml\projects\repomind-agent`):**
  - نمط `make_retrieval_tool_from_text` يُعمم مباشرةً لبناء أدوات استعلام منفصلة لكل فهرس في المستودع (أداة لفهرس الكود `AST Index`، وأداة للوثائق و`README`، وأداة لفحص `Git Diff`).
  - استخدام `Command(update=..., goto=...)` يبسّط الانتقال الثنائي بين **وكيل استكشاف الكود (`Code Researcher`)** و**وكيل صياغة تقرير الأثر (`Impact Writer`)**؛ فإذا اكتشف الكاتب غياب مسار اختبار (`Test Coverage`) لتبعية معينة، يرجع عبر `Command(goto="researcher")` لجلب الملفات الناقصة.
- **في `SofraAI` (`M4`):**
  - تغليف الرسالة بـ `HumanMessage(name=...)` مهم عملياً عند استخدام مزودي استدلال متعددين (`LiteLLM Failover` بين `Groq` و`Gemini`) لتجنب أخطاء ترتيب الأدوار (`Role Ordering`).
  - أما إشارة التوقف النصية `FINAL ANSWER` فغير مأمونة وحدها في بوت واتساب؛ في `SofraAI` نستخدم `Structured Output` أو `FSM State` حتمي يتحكم بانتقال المراحل بدلاً من البحث عن سلسلة نصية داخل رد النموذج.

---

## 5. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **ما فائدة استخدام `Command` مع `Literal[...]` بدلاً من `add_conditional_edges` في `LangGraph`؟**
   - `Command` يجمع تحديث الـ `State` (`update`) وقرار الانتقال (`goto`) داخل نفس العقدة في استدعاء واحد، مما يقلل الكود المكرر، وتتيح صياغة النوع `Command[Literal["node_a", END]]` لـ `LangGraph` استنتاج حواف الرسم البياني وتصويره تلقائياً دون كتابة `add_edge` لكل انتقال.
2. **لماذا نعيد تغليف مخرجات الوكيل داخل `HumanMessage(content=..., name=...)` قبل تسليمها للوكيل التالي؟**
   - لأن بعض مزودي الـ `LLM` لا يسمحون بأن تكون آخر رسالة في قائمة `messages` المدخلة من نوع `AIMessage`؛ تغليفها كـ `HumanMessage` مع `name` يحدد هوية الوكيل المرسل ويحافظ على توافق التنفيذ عبر المزودين.
3. **ما الخطر الخفي في استخدام دالة `get_next_node` المعتمدة على `"FINAL ANSWER" in last_message.content`؟**
   - قد يكتب وكيل البحث عبارة `"FINAL ANSWER"` بالخطأ فينتهي الرسم البياني قبل أن يعمل وكيل الكتابة، أو ينسى الكاتب كتابتها فتستمر الحلقة حتى `recursion_limit`. المعالجة الإنتاجية تكون بتحديد أدوار صارمة في الـ `Prompt` أو استخدام حقول حالة مهيكلة (`Structured Output`).

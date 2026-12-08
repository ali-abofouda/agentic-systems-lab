# تنفيذ الذاكرة في الوكيل (`Agent With Memory Implementation`)

> **المفهوم المحوري:** تحويل الوكيل من عديم الحالة (`Stateless`) ينسى كل استدعاء بمجرد انتهائه إلى وكيل ذي ذاكرة (`Stateful Persistence`) عبر `Checkpointer` (`MemorySaver`) ومعرّف الجلسة `thread_id`.

---

## 1. المشكلة الهندسية التي يحلها النمط

في `ReAct Agent` الأساسي (بدون `Checkpointer`)، يكون كل استدعاء `graph.invoke(...)` معزولاً تماماً:
- في النداء الأول: تسأل الوكيل *"ما ناتج `5 + 8`؟"* فيجيب `13`.
- في النداء الثاني: تسأله *"اقسم الناتج على `5`"*، فيرد: *"لم تحدد الرقم المطلوب قسمته!"*.

**السبب:** الرسم البياني لا يحفظ `State` السابق بين الاستدعاءات المتتالية؛ أي أن الـ `State` يبدأ فارغاً مع كل `invoke` جديدة.

---

## 2. كيف تعمل الذاكرة في `LangGraph`؟

يعتمد `LangGraph` على طبقة استمرارية مدمجة (`Built-in Persistence Layer`) تتكون من أربعة مفاهيم مترابطة:

### أ. الـ `Super Steps` (الخطوات الفائقة)
- **العقد المتسلسلة (`Sequential Nodes`):** كل عقدة تُعد `Super Step` منفصلاً يُحدَّث بعده الـ `State`.
- **العقد المتوازية (`Parallel Nodes`):** العقد التي تعمل بالتوازي في نفس المرحلة تتشارك نفس الـ `Super Step` وترى نفس نسخة الـ `State` المحدثة قبلها.

### ب. نقاط الحفظ (`Checkpoints`)
عند كل `Super Step`، يقوم الـ `Checkpointer` بتغليف وحفظ:
- حالة الـ `Graph` الحالية (`State Values` مثل `messages`).
- البيانات الوصفية (`Metadata`) ومعرّف الخطوة.
- العقدة التالية المقرر تنفيذها (`Next Node`).

### ج. الخيوط (`Threads` و`thread_id`)
- الـ `Thread` هو **حاوية تجمع كل الـ `Checkpoints` الخاصة بمحادثة أو مستخدم معين**.
- يُمرر عند التشغيل عبر `config={"configurable": {"thread_id": "..."}}`.
- عند استدعاء الـ `Graph` بنفس `thread_id`، يسترجع آخر `Checkpoint` ويواصل المحادثة من حيث انتهت؛ أما عند تمرير `thread_id` مختلف، فتبدأ محادثة معزولة تماماً.

### د. `MemorySaver`
- أبسط أنواع الـ `Checkpointer` في `LangGraph`؛ يحفظ الـ `Checkpoints` في الذاكرة العشوائية (`In-Memory Key-Value Store`).
- يُفعَّل بسطر واحد عند بناء الـ `Graph`:

```python
from langgraph.checkpoint.memory import MemorySaver

memory = MemorySaver()
graph_with_memory = builder.compile(checkpointer=memory)
```

---

## 3. تدفق التنفيذ مع الذاكرة (`Mermaid`)

```mermaid
sequenceDiagram
    participant U as User
    participant G as StateGraph (ReAct)
    participant M as Checkpointer (MemorySaver)

    U->>G: Turn 1 + thread_id="user-1"
    G->>M: Load latest checkpoint (None -> fresh state)
    G->>G: Run LLM -> ToolNode -> LLM
    G->>M: Save checkpoints at each Super Step
    G-->>U: Response 1

    U->>G: Turn 2 ("Divide that by 5") + thread_id="user-1"
    G->>M: Load checkpoint for thread_id="user-1"
    M-->>G: Restores Turn 1 messages + tool results
    G->>G: LLM sees full context and executes tool
    G->>M: Save updated checkpoints
    G-->>U: Response 2
```

---

## 4. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | `MemorySaver` (للتطوير فقط) | قواعد البيانات الخارجية (`PostgresSaver` / `SqliteSaver`) |
| :--- | :--- | :--- |
| **الديمومة (`Durability`)** | تضيع الذاكرة فور إعادة تشغيل السيرفر (`RAM`) | تحفظ الـ `Checkpoints` بشكل دائم وتتحمل الأعطال وإعادة التشغيل |
| **التوسع (`Scaling`)** | لا يصلح مع عدة خوادم (`Multi-Worker / Cloud Run`) | يدعم مشاركة الحالة بين عدة خوادم عبر `thread_id` |
| **نمو السياق (`State Bloat`)** | تراكم الرسائل مع `add_messages` يرفع التكلفة والـ `Latency` | يتطلب تلخيصاً أو قصاً للرسائل (`Trim / Summarize Messages`) |

---

## 5. الإسقاط على مشروع `SofraAI` (`M4`)

- **اختيار الـ `Checkpointer`:** في الإنتاج على `SofraAI` نستخدم `PostgresSaver` بدلاً من `MemorySaver` حتى لا تضيع سلة العميل أو حالة الطلب عند إعادة تشغيل حاوية `Docker`.
- **تصميم `thread_id` لعزل المستأجرين (`Multi-Tenant Isolation`):**
  نربط الـ `thread_id` بهوية المطعم ورقم العميل معاً: `f"{tenant_id}:{customer_phone}"`؛ مما يضمن عدم تداخل محادثات نفس العميل بين مطعمين مختلفين.
- **ميزة إضافية من الـ `Checkpoints`:** تتيح استئناف المحادثة بسلاسة بعد تدخل الموظف البشري (`Human Takeover`) أو بعد إزالة التوقف (`Interrupt / Resume`).

---

## 6. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **ما الفرق بين `State` و`Checkpointer` و`Thread` في `LangGraph`؟**
   - `State` هو هيكل البيانات المتداول أثناء التشغيل، والـ `Checkpointer` هو الآلية التي تحفظ لقطات الـ `State` بعد كل `Super Step`، أما `Thread` (عبر `thread_id`) فهو المفتاح الذي يجمع لقطات محادثة واحدة ويعزلها عن باقي المستخدمين.
2. **لماذا لا نستخدم `MemorySaver` في بيئة الإنتاج؟**
   - لأنه يخزن البيانات في `RAM` فقط؛ فيفقد كل المحادثات عند إعادة التشغيل ولا يعمل مع تعدد الخوادم (`Horizontal Scaling`). البديل الإنتاجي هو `PostgresSaver` أو `Redis` / `SQLite` حسب البنية.
3. **ما هو الـ `Super Step` في `LangGraph`؟**
   - هو وحدة التنفيذ التي يُحفظ عندها الـ `Checkpoint`؛ كل عقدة متسلسلة تمثل `Super Step` مستقلاً، بينما تتشارك العقد المتوازية في نفس المرحلة نفس الـ `Super Step`.

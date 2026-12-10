# 03 - أساسيات LangGraph والأنظمة متعددة الوكلاء المعتمدة على الحالة (LangGraph Fundamentals & Stateful Multi-Actor Systems)

مرحباً بك في **المرحلة الثالثة (`03-langgraph-fundamentals`)** من معمل الأنظمة الوكيلة (`agentic-systems-lab`). تركز هذه المرحلة على الانتقال الجذري من السلاسل الخطية (`Linear Chains`) إلى **الرسوم البيانية الموجهة التكرارية (`Cyclic Stateful Graphs`)** باستخدام إطار العمل الرائد **`LangGraph`**.

---

## خريطة المحاضرات في هذه المرحلة (Lectures Roadmap)

| رقم المحاضرة | عنوان المحاضرة | الدليل النظري والمعماري | الكود المرجعي (`stages/`) | المعمل التفاعلي (`playground/`) | الحالة |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **68** | مقدمة LangGraph وهندسة النظم المعتمدة على الحالة (Stateful Multi-Actor Systems, Pregel, Checkpointing, HITL) | [`01-langgraph-foundations-master-guide.md`](./01-langgraph-foundations-master-guide.md) | [`01-langgraph-introduction.ipynb`](../../notebooks/03-langgraph-fundamentals/stages/01-langgraph-introduction/01-langgraph-introduction.ipynb) | [`01-langgraph-introduction.ipynb`](../../notebooks/03-langgraph-fundamentals/playground/01-langgraph-introduction.ipynb) | مكتمل |
| **69** | إعداد بيئة عمل LangGraph وهندسة المراقبة والتتبع (Prefix Environments, VS Code Kernel, Secrets & Telemetry) | [`02-langgraph-environment-and-telemetry-master-guide.md`](./02-langgraph-environment-and-telemetry-master-guide.md) | [`02-environment-and-workspace-setup.ipynb`](../../notebooks/03-langgraph-fundamentals/stages/02-environment-and-workspace-setup/02-environment-and-workspace-setup.ipynb) | [`02-environment-and-workspace-setup.ipynb`](../../notebooks/03-langgraph-fundamentals/playground/02-environment-and-workspace-setup.ipynb) | مكتمل |
| **70 - 72** | مزودات الاستدلال، معمارية LPU، والتتبع عبر LangSmith (OpenAI, Groq LPU Economics, LangSmith Observability) | [`03-providers-and-telemetry-master-guide.md`](./03-providers-and-telemetry-master-guide.md) | [`03-providers-and-telemetry-setup.ipynb`](../../notebooks/03-langgraph-fundamentals/stages/03-providers-and-telemetry-setup/03-providers-and-telemetry-setup.ipynb) | [`03-providers-and-telemetry-setup.ipynb`](../../notebooks/03-langgraph-fundamentals/playground/03-providers-and-telemetry-setup.ipynb) | مكتمل |
| **73** | بناء تدفقات العمل الأساسية وهندسة العقد ومخطط الحالة (Simple Graph Workflows, TypedDict State, Pure Python Nodes & Routing) | [`04-simple-workflow-state-and-nodes-master-guide.md`](./04-simple-workflow-state-and-nodes-master-guide.md) | [`04-simple-workflow-state-and-nodes.ipynb`](../../notebooks/03-langgraph-fundamentals/stages/04-simple-workflow-state-and-nodes/04-simple-workflow-state-and-nodes.ipynb) | [`04-simple-workflow-state-and-nodes.ipynb`](../../notebooks/03-langgraph-fundamentals/playground/04-simple-workflow-state-and-nodes.ipynb) | مكتمل |
| **74** | تجميع الجراف والفحص البصري والاستدعاء التنفيذي (StateGraph Compilation, Mermaid Visualization, and Graph Invocation) | [`05-graph-compilation-and-visualization-master-guide.md`](./05-graph-compilation-and-visualization-master-guide.md) | [`05-graph-compilation-and-visualization.ipynb`](../../notebooks/03-langgraph-fundamentals/stages/05-graph-compilation-and-visualization/05-graph-compilation-and-visualization.ipynb) | [`05-graph-compilation-and-visualization.ipynb`](../../notebooks/03-langgraph-fundamentals/playground/05-graph-compilation-and-visualization.ipynb) | مكتمل |
| **75** | بناء أول روبوت محادثة مدعوم بنماذج اللغة ومجمعات الحالة والبث التدفقي (LLM Chatbot with Reducers and Streaming) | [`06-llm-chatbot-with-reducers-and-streaming-master-guide.md`](./06-llm-chatbot-with-reducers-and-streaming-master-guide.md) | [`06-llm-chatbot-with-reducers-and-streaming.ipynb`](../../notebooks/03-langgraph-fundamentals/stages/06-llm-chatbot-with-reducers-and-streaming/06-llm-chatbot-with-reducers-and-streaming.ipynb) | [`06-llm-chatbot-with-reducers-and-streaming.ipynb`](../../notebooks/03-langgraph-fundamentals/playground/06-llm-chatbot-with-reducers-and-streaming.ipynb) | مكتمل |

---

## الأهداف المعمارية والعملية لهذه المرحلة
1. **فهم نموذج الحوسبة التزامنية الفائقة (Bulk Synchronous Parallel - BSP)** المستوحى من نظام `Google Pregel` و `Apache Beam`.
2. **التحول من الـ DAG إلى الرسوم البيانية الدائرية (`Cyclic Graphs`)**: تمكين حلقات الاسترجاع التكراري، التفكير الذاتي (`Self-Reflection`)، ومعالجة الأخطاء.
3. **إدارة الحالة المشتركة (`State Management & Reducers`)**: هيكلة بيانات الحالة وضمان تحديثها الآمن عبر عقد الجراف دون تضارب.
4. **نقاط التفتيش والذاكرة المستمرة (`Checkpointing & Time Travel`)**: تسجيل لقطات الحالة (`Snapshots`) بعد كل خطوة لتوفير استمرارية الجلسات والتراجع الزمني.
5. **التدخل البشري في حلقة التنفيذ (`Human-in-the-Loop - HITL`)**: إيقاف الجراف عند نقاط محددة للموافقة البشرية وتعديل الحالة قبل الاستئناف.

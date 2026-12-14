# الوكلاء الهرمية مع RAG (`Hierarchical Agents With RAG`)

> **المفهوم المحوري:** عندما يصبح دور العامل الواحد معقداً جداً أو يزداد عدد الوكلاء بحيث يعجز مشرف واحد عن إدارتهم بكفاءة، نوزّع العمل **هرمياً (`Hierarchical Composition`)** عبر بناء **رسوم بيانية فرعية (`Subgraphs`)**، لكل فريق مشرف أوسط (`Mid-Level Supervisor`)، ويربطها جميعاً **مشرف أعلى (`Top-Level Supervisor`)**.

---

## 1. المشكلة الهندسية التي يحلها النمط

في معمارية **`Single Supervisor`**:
- يدير مشرف واحد كل الوكلاء مباشرةً.
- عند توسع النظام (مثلاً `5–10` وكلاء بأدوات متباينة من البحث واستخلاص الويب إلى التخطيط وكتابة الملفات وتوليد الرسوم البيانية)، تتضخم قائمة خيارات المشرف، ويختلط سياق البحث مع سياق التنفيذ، وتضعف دقة التوجيه.

**الحل في `Hierarchical Multi-Agent RAG`:**
- تقسيم المهام إلى **فرق متخصصة (`Subgraphs`)**:
  - **مشرف أعلى (`Top-Level Supervisor`):** يقرّر فقط أي فريق يجب أن يعمل الآن (`research_team` أم `writing_team`) أو متى ينتهي العمل (`FINISH`).
  - **مشرفو الفرق (`Mid-Level Supervisors`):** كل مشرف يدير فقط `2–3` وكلاء في مجاله الضيق، مما يحافظ على صغر نافذة السياق ودقة اختيار الأداة.

---

## 2. مكونات التطبيق (`Subgraphs`, `Tools`, `make_supervisor_node`, `Command`)

### أ. مصنع المشرف القابل لإعادة الاستخدام (`make_supervisor_node`)
بدلاً من كتابة عقدة توجيه جديدة لكل مستوى، ننشئ دالة مصنع `make_supervisor_node(llm, members)`:
- تضيف خيار `"FINISH"` إلى قائمة الأعضاء `members`.
- تستخدم `llm.with_structured_output(Router)` لإجبار النموذج على إرجاع اسم عضو صالح أو `"FINISH"`.
- تحول `"FINISH"` إلى `END` وتعيد `Command(goto=goto, update={"next": goto})`.

### ب. الفريق الأول — فريق البحث (`research_graph`)
يديره `research_supervisor_node` ويضم وكيلين:
1. **`search`:** `ReAct Agent` مربوط بأداة الاسترجاع الداخلي `internal_research_notes` (`FAISS` + `FastEmbedEmbeddings`) وأداة البحث الخارجي `web_search` (`Tavily`).
2. **`web_scraper`:** `ReAct Agent` مربوط بأداة `scrape_webpages` (`WebBaseLoader`) لقراءة محتوى روابط محددة.

### ج. الفريق الثاني — فريق كتابة المستندات (`paper_writing_graph`)
يديره `doc_writing_supervisor_node` فوق مجلد عمل مشترك (`WORKING_DIRECTORY` عبر `TemporaryDirectory`) ويضم ثلاثة وكلاء:
1. **`note_taker`:** يبني الهيكل التنظيمي (`create_outline`) ويقرأ الملفات (`read_document`).
2. **`doc_writer`:** يكتب المستندات ويعدلها (`write_document`, `edit_document`, `read_document`).
3. **`chart_generator`:** ينفذ أكواد Python لإنشاء الرسوم البيانية أو الحسابات (`python_repl_tool` عبر `PythonREPL` في `langchain-experimental`).

### د. تجميع الهرم الأعلى (`super_graph`) وعزل السياق
تُغلف كل `Subgraph` داخل دالة استدعاء (`call_research_team` و`call_paper_writing_team`) تمرّر آخر رسالة لازمة فقط إلى الرسم الفرعي، ثم تُرجع مخرج الفريق إلى `"supervisor"` عبر `Command(update=..., goto="supervisor")`.

### هـ. مخطط المعمارية الهرمية (`Mermaid`)

```mermaid
flowchart TD
    START((START)) --> TOP["Top-Level Supervisor (teams_supervisor)"]
    TOP -->|research_team| RT["Research Team Subgraph"]
    TOP -->|writing_team| WT["Writing Team Subgraph"]
    TOP -->|FINISH| END((END))

    subgraph RT["Research Team (research_graph)"]
        RS["Research Supervisor"] --> S["search (FAISS RAG + Tavily)"]
        RS --> WS["web_scraper (WebBaseLoader)"]
        S --> RS
        WS --> RS
    end

    subgraph WT["Document Authoring Team (paper_writing_graph)"]
        DS["Doc Writing Supervisor"] --> NT["note_taker (create_outline)"]
        DS --> DW["doc_writer (write / edit)"]
        DS --> CG["chart_generator (PythonREPL)"]
        NT --> DS
        DW --> DS
        CG --> DS
    end
```

---

## 3. مقارنة معمارية شاملة لأنماط `Multi-Agent RAG`

| النمط | آلية التنسيق | متى نستخدمه؟ | التحدي الرئيسي |
| :--- | :--- | :--- | :--- |
| **`Multi-Agent Network`** | لا مركزي عبر `Command` بين الوكلاء مباشرة | فريق صغير (`2–3` وكلاء) بتدفق مرن أو دائري | تعقد الحواف عند إضافة وكلاء جدد |
| **`Supervisor`** | مشرف مركزي واحد يوزع المهام بالتسلسل | عدة تخصصات واضحة (`3–5` وكلاء) بأدوار مستقلة | قد يصبح المشرف نقطة اختناق مع كبر عدد الوكلاء |
| **`Hierarchical`** | مشرف أعلى + مشرفو فرق + `Subgraphs` | أنظمة كبيرة ومعقدة تنقسم إلى فرق متعددة المهام | أعلى في الكمون واستهلاك التوكنز؛ يتطلب عزل سياق صارم |

---

## 4. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | الأثر في الإنتاج | المعالجة المطلوبة |
| :--- | :--- | :--- |
| **مخاطر `PythonREPL`** | تنفيذ كود يولّده الـ `LLM` مباشرةً على الخادم يمثل ثغرة أمنية خطيرة (`Arbitrary Code Execution`) | عزل التنفيذ داخل حاويات معزولة (`Sandbox / E2B / Docker`) في الإنتاج وعدم تشغيل `PythonREPL` خام |
| **تضخم التوكنز والكمون** | وجود 3 مستويات من المشرفين + وكلاء `ReAct` يرفع عدد نداءات الـ `LLM` بشكل ملحوظ | عزل سياق كل `Subgraph` بتمرير الخلاصة فقط، وتفعيل **التخزين المؤقت (`Caching`)** والنماذج السريعة في المشرفين |
| **الحلقات بين المشرف والأعضاء** | قد يعيد المشرف استدعاء نفس الفريق أكثر من مرة | ضبط `recursion_limit` واضح، وتصميم تعليمات دقيقة لمشرف الفريق للانتقال إلى `FINISH` فور تحقق الهدف |

---

## 5. الإسقاط على مشروعي `RepoMind` و`SofraAI` (`M4`)

- **في `RepoMind` (`D:\Code\ai-ml\projects\repomind-agent`):**
  - يمكن توسيع `RepoMind` إلى معمارية هرمية عند تحليل مستودعات ضخمة:
    - **فريق الاستكشاف (`Code Discovery Team`):** مشرف أوسط يدير وكيل `AST Code RAG` + وكيل `Git History / Diff` + وكيل `Docs RAG`.
    - **فريق التحليل والتقارير (`Impact & Report Team`):** مشرف أوسط يدير وكيل تحليل التبعيات + وكيل كتابة تقرير الأثر بصيغة `Markdown`.
- **في `SofraAI` (`M4`):**
  - لا يُستخدم النمط الهرمي الكامل في محادثات الواتساب اللحظية بسبب الكمون العالي (`Latency`) وتعدد نداءات الـ `LLM`؛ بل يُكتفى بـ `Constrained FSM` أو `Single Supervisor` خفيف وسريع.

---

## 6. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **متى ننتقل من `Single Supervisor` إلى `Hierarchical Multi-Agent`؟**
   - عندما يزداد عدد الوكلاء أو تتعقد مهام العامل الواحد إلى مهام فرعية متعددة؛ تقسيمهم إلى `Subgraphs` بقيادة مشرفين وسطيين يحافظ على دقة التوجيه وعزل السياق.
2. **كيف يتم عزل سياق كل فريق عند استدعاء `Subgraph` في `LangGraph`؟**
   - بتمرير آخر رسالة أو ملخص الطلب فقط إلى `subgraph.invoke(...)` عبر دالة الغلاف (مثل `call_research_team`) بدلاً من تمرير تاريخ أدوات الفرق الأخرى بالكامل.
3. **ما أكبر خطر أمني في إعطاء وكيل أداة `PythonREPL` في الإنتاج، وكيف نعالجه؟**
   - خطر تنفيذ كود ضار أو غير آمن على الخادم (`RCE`)؛ يُعالج بتشغيل الكود داخل بيئة معزولة (`Sandboxed Container` مثل `E2B` أو حاوية مقيدة الصلاحيات والشبكة).

# تخطيط وتفكيك الاستعلامات (`Query Planning And Decomposition`)

> **المفهوم المحوري:** تفكيك سؤال معقد يغطي عدة مواضيع إلى **أسئلة فرعية مستقلة وصريحة (`Q1, Q2, Q3`)**، ثم تنفيذ الاسترجاع لكل سؤال فرعي على حدة، وأخيراً دمج النتائج في إجابة واحدة شاملة (**`Plan All -> Retrieve All -> Answer Once`**).

---

## 1. الفرق الدقيق بين `Query Planning & Decomposition` و`Chain of Thoughts (CoT)`

| وجه المقارنة | `Chain of Thoughts (CoT)` | `Query Planning & Decomposition` |
| :--- | :--- | :--- |
| **الهدف** | تمكين الـ `LLM` من الاستدلال خطوة بخطوة | تقسيم سؤال مركب إلى أسئلة فرعية مستقلة للبحث الدقيق |
| **شكل المخرج** | خطوات تفكير متسلسلة (`Reasoning Steps`) | أسئلة فرعية صريحة ومنفصلة (`Q1`, `Q2`, `Q3`) |
| **نمط التنفيذ** | `Think -> Retrieve -> Think -> Answer` | **`Plan All -> Retrieve All -> Answer Once`** |
| **الاستفادة من التوازي** | الخطوات غالباً مترابطة | الأسئلة الفرعية مستقلة ويمكن استرجاعها **بالتوازي (`Parallel Retrieval`)** |

---

## 2. كيف يعمل التدفق في `LangGraph`؟

```mermaid
flowchart LR
    START((START)) --> PLAN["planner (plan_query)"]
    PLAN -->|sub_questions: Q1, Q2, Q3| RET["retriever (retrieve_for_each)"]
    RET -->|aggregated unique docs| RESP["responder (generate_final_answer)"]
    RESP -->|consolidated answer| END((END))
```

### مكونات الـ `State` والعقد الثلاث
1. **حالة الـ `Graph` (`RAGState`):** تضم `question`, `sub_questions`, `retrieved_docs`, و`answer`.
2. **`plan_query` (`planner`):** يفكك السؤال المعقد إلى `2–3` أسئلة فرعية واضحة ومستقلة.
3. **`retrieve_for_each` (`retriever`):** يمر على كل سؤال فرعي في `state.sub_questions`، يستدعي `retriever.invoke(q)`، ويزيل التكرار قبل حفظها في `retrieved_docs`.
4. **`generate_final_answer` (`responder`):** يجمع كل المقاطع المسترجعة كـ `context` ويطلب من الـ `LLM` صياغة إجابة نهائية متكاملة تجيب عن السؤال الأصلي بجميع جوانبه.

---

## 3. مقايضات الإنتاج (`Production Trade-offs`)

| البعد الهندسي | الخطر الشائع | المعالجة الإنتاجية |
| :--- | :--- | :--- |
| **خلط المواضيع أثناء التفكيك (`Cross-Topic Drift`)** | قد يولّد الـ `LLM` سؤالاً فرعياً غير منطقي يربط موضوعين منفصلين (مثل *"ما دور Agent Loops في توليد الفيديو؟"*) | التوجيه الصارم في الـ `Prompt` لفصل كل موضوع في سؤال مستقل + استخدام `with_structured_output(QueryPlan)` |
| **الكمون (`Latency`)** | الاسترجاع المتسلسل لكل سؤال فرعي يزيد زمن الاستجابة | تنفيذ استعلامات `Q1, Q2, Q3` بالتوازي (`ThreadPoolExecutor` / `asyncio.gather`) |
| **تضخم السياق (`Context Stuffing`)** | دمج نتائج `3` أسئلة × `k=4` يساوي `12` مقطعاً | إزالة التكرار (`Deduplication`) وتحديد `k=2` أو `k=3` لكل سؤال فرعي |

---

## 4. الإسقاط على مشروعي `RepoMind` و`SofraAI` (`M4`)

- **في `RepoMind`:** يفكك السؤال المركب *"ماذا سيتأثر لو عدلنا `db.py` وهل الاختبارات تغطيه؟"* إلى استعلامين مستقلين: الأول لملفات الكود المستدعية، والثاني لملفات الاختبارات.
- **في `SofraAI` (`M4`):** عند قول العميل *"عندكم برجر دجاج حار وهل في توصيل للمعادي؟"*، ينقسم الطلب إلى استعلامين متوازيين: بحث في المنيو (`search_menu`) وفحص منطقة التوصيل (`check_delivery_zone`).

---

## 5. أسئلة مقابلات مرتبطة (`Interview Q&A`)

1. **ما الفرق بين `Query Decomposition` و`Chain of Thoughts`؟**
   - `CoT` يقسّم السؤال إلى خطوات تفكير مترابطة للاستدلال المرحلي، بينما `Query Decomposition` يقسمه إلى أسئلة فرعية مستقلة وقابلة للتنفيذ المتوازي (`Plan All -> Retrieve All -> Answer Once`).
2. **كيف تتفادى إنتاج أسئلة فرعية هجينة غير منطقية عند تفكيك سؤال يجمع موضوعين؟**
   - بكتابة تعليمات صريحة تمنع خلط المواضيع غير المرتبطة واستخدام `with_structured_output` مع `Pydantic` لتحديد سقف `2–3` أسئلة واضحة.

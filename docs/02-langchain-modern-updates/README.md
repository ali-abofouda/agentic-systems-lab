<div dir="rtl">

# 02 - تحديثات LangChain الحديثة وبناء الوكلاء (LangChain v1+ Modern Ecosystem)
### Comprehensive Architectural Guide (`docs/02-langchain-modern-updates/`)

المرحلة الثانية في معمل الأنظمة الوكيلة (`agentic-systems-lab`)، وتركز على تحديثات الجيل الأول الحديث (`LangChain v1+`)، وإدارة بيئات المشاريع عبر مدير الحزم السريع **`uv`**، وبناء الوكلاء الموحدين، والمخرجات المهيكلة، وبنية الـ Middleware.

---

## الأدلة المعمارية الموحدة للمرحلة (Master Guides)

1. 📄 **[الدليل الشامل 01: تحديثات LangChain الحديثة وبيئة التطوير السريعة (01-langchain-v1-ecosystem-master-guide.md)](./01-langchain-v1-ecosystem-master-guide.md)** *(المحاضرات 57 و 58)*
   * التحول المعماري من سلاسل `LangChain 0.x` إلى `LangChain v1+`، بنية الـ `Middleware`، ومدير الحزم السريع `uv` وحوكمة مفاتيح الـ API.

2. 📄 **[الدليل الشامل 02: بناء الوكلاء الموحدين واستدعاء الأدوات في LangChain v1+ (02-unified-agents-and-tool-calling-master-guide.md)](./02-unified-agents-and-tool-calling-master-guide.md)** *(المحاضرات 59 و 61)*
   * قيد انقطاع التدريب (`Cutoff Date`)، دالة `create_agent`، تطور طوبولوجيا الرسم البياني، المزخرف `@tool` وتوليد الـ Schema، ربط الأدوات عبر `model.bind_tools()`، وحلقة التنفيذ اليدوية (`Manual Tool Execution Loop`).

3. 📄 **[الدليل الشامل 03: أنماط تنفيذ النماذج — البث اللحظي والمعالجة المتوازية (03-model-execution-streaming-and-batch-master-guide.md)](./03-model-execution-streaming-and-batch-master-guide.md)** *(المحاضرة 60)*
   * مقارنة الكمون وزمن أول توكن (`TTFT`) بين `invoke()` و `stream()` و `batch()`، تفريغ الذاكرة المؤقتة (`flush=True`)، وضبط سقف التوازي (`max_concurrency`) للوقاية من أخطاء `HTTP 429`.

4. 📄 **[الدليل الشامل 04: بنية الرسائل والبيانات الوصفية وتتبع التوكنز (04-messages-architecture-and-telemetry-master-guide.md)](./04-messages-architecture-and-telemetry-master-guide.md)** *(المحاضرة 62)*
   * تفكيك الرسالة (`Role`, `Content`, `Metadata`)، المقارنة بين `Text Prompts` و `Message Prompts`، هندسة `SystemMessage` الغنية، حقن `AIMessage` يدوياً، ربط `ToolMessage` برقم الطلب `tool_call_id`، ومراقبة تكلفة التوكنز عبر `usage_metadata`.

5. 📄 **[الدليل الشامل 05: المخرجات المهيكلة الثلاثية (`Pydantic` مقابل `TypedDict` مقابل `Dataclasses`) وفحص قدرات النماذج (`05-structured-outputs-pydantic-master-guide.md`)](./05-structured-outputs-pydantic-master-guide.md)** *(المحاضرات 63 - 65)*
   * ربط المخططات بـ `model.with_structured_output()` و `create_agent(..., response_format=...)`، المقارنة الثلاثية الشاملة بين `Pydantic` و `TypedDict` و `@dataclass`، استخراج الرسالة الخام عبر `include_raw=True`، ومراقبة قدرات النموذج بـ `model.profile`.

---

## فهرس المشاريع البرمجية التابعة للمرحلة

| الرقم | عنوان الموضوع البرمجي | المحاضرة المقابلة | الكود المرجعي (`stages/`) | معمل التجربة (`playground/`) | الحالة |
| :---: | :--- | :---: | :---: | :---: | :---: |
| 01 | **استكشاف منظومة LangChain v1+ وإعداد بيئة UV** | Lecture 57 | [`01-langchain-uv-setup-and-ecosystem.ipynb`](../../notebooks/02-langchain-modern-updates/stages/01-langchain-uv-setup-and-ecosystem/01-langchain-uv-setup-and-ecosystem.ipynb) | [`01-langchain-uv-setup-and-ecosystem.ipynb`](../../notebooks/02-langchain-modern-updates/playground/01-langchain-uv-setup-and-ecosystem.ipynb) | مكتمل |
| 02 | **تأسيس البيئة الافتراضية وحوكمة المكتبات والمفاتيح بـ UV** | Lecture 58 | [`02-uv-environment-and-keys-setup.ipynb`](../../notebooks/02-langchain-modern-updates/stages/02-uv-environment-and-keys-setup/02-uv-environment-and-keys-setup.ipynb) | [`02-uv-environment-and-keys-setup.ipynb`](../../notebooks/02-langchain-modern-updates/playground/02-uv-environment-and-keys-setup.ipynb) | مكتمل |
| 03 | **بناء أول وكيل موحد واستدعاء الأدوات عبر `create_agent`** | Lecture 59 | [`03-creating-first-unified-agent.ipynb`](../../notebooks/02-langchain-modern-updates/stages/03-creating-first-unified-agent/03-creating-first-unified-agent.ipynb) | [`03-creating-first-unified-agent.ipynb`](../../notebooks/02-langchain-modern-updates/playground/03-creating-first-unified-agent.ipynb) | مكتمل |
| 04 | **البث اللحظي للتوكنز والمعالجة المتوازية (`stream` & `batch`)** | Lecture 60 | [`04-model-streaming-and-batch.ipynb`](../../notebooks/02-langchain-modern-updates/stages/04-model-streaming-and-batch/04-model-streaming-and-batch.ipynb) | [`04-model-streaming-and-batch.ipynb`](../../notebooks/02-langchain-modern-updates/playground/04-model-streaming-and-batch.ipynb) | مكتمل |
| 05 | **إنشاء الأدوات المخصصة (`@tool`) وحلقة التنفيذ اليدوية (`bind_tools`)** | Lecture 61 | [`05-tools-creation-and-execution-loop.ipynb`](../../notebooks/02-langchain-modern-updates/stages/05-tools-creation-and-execution-loop/05-tools-creation-and-execution-loop.ipynb) | [`05-tools-creation-and-execution-loop.ipynb`](../../notebooks/02-langchain-modern-updates/playground/05-tools-creation-and-execution-loop.ipynb) | مكتمل |
| 06 | **بنية الرسائل الأربعة والبيانات الوصفية وتتبع التوكنز** | Lecture 62 | [`06-messages-architecture-and-metadata.ipynb`](../../notebooks/02-langchain-modern-updates/stages/06-messages-architecture-and-metadata/06-messages-architecture-and-metadata.ipynb) | [`06-messages-architecture-and-metadata.ipynb`](../../notebooks/02-langchain-modern-updates/playground/06-messages-architecture-and-metadata.ipynb) | مكتمل |
| 07 | **المخرجات المهيكلة والتحقق عبر `Pydantic` والهياكل المتداخلة** | Lecture 63 | [`07-structured-output-pydantic.ipynb`](../../notebooks/02-langchain-modern-updates/stages/07-structured-output-pydantic/07-structured-output-pydantic.ipynb) | [`07-structured-output-pydantic.ipynb`](../../notebooks/02-langchain-modern-updates/playground/07-structured-output-pydantic.ipynb) | مكتمل |
| 08 | **المخرجات المهيكلة عبر `TypedDict` وفحص قدرات النماذج (`model.profile`)** | Lecture 64 | [`08-structured-output-typeddict-and-profile.ipynb`](../../notebooks/02-langchain-modern-updates/stages/08-structured-output-typeddict-and-profile/08-structured-output-typeddict-and-profile.ipynb) | [`08-structured-output-typeddict-and-profile.ipynb`](../../notebooks/02-langchain-modern-updates/playground/08-structured-output-typeddict-and-profile.ipynb) | مكتمل |
| 09 | **المخرجات المهيكلة عبر `@dataclass` وتكامل `create_agent response_format`** | Lecture 65 | [`09-structured-output-dataclasses-and-agents.ipynb`](../../notebooks/02-langchain-modern-updates/stages/09-structured-output-dataclasses-and-agents/09-structured-output-dataclasses-and-agents.ipynb) | [`09-structured-output-dataclasses-and-agents.ipynb`](../../notebooks/02-langchain-modern-updates/playground/09-structured-output-dataclasses-and-agents.ipynb) | مكتمل |

---

## المعايير الهندسية للمرحلة
* **`stages/`**: كود إنتاجي Senior مسبق التنفيذ بمخرجاته الكاملة، بتوثيق إنجليزي فني صارم وخالٍ من الرموز التعبيرية مع فحوصات `Assertions`.
* **`playground/`**: كشكول تجارب تفاعلي ودود باللغة العربية البسيطة يتيح التجربة الحرة وتعديل المعاملات والمسارات دون قيود.
* **`docs/`**: دليل معماري موحد وفائق الدقة يجمع النظرية والرياضيات والأنظمة في مرجع شامل متماسك.

</div>

# نشر مساعد دعم فيرب على Render (مجاني، بدون كارت بنكي)

الحزمة دي جاهزة للنشر على **Render** كخدمة Web Service مجانية بالكامل من Docker.
مفيش كارت بنكي، ومفيش حاجة مدفوعة.

## ليه Render؟

- الخطة المجانية بتشغّل **Docker** كامل، يعني FastAPI + SQLite + ملفات المعرفة شغالين زي ما هما.
- **بدون كارت بنكي** لخدمة من نوع Free.
- المنصة بتدي **750 ساعة شهريًا** لخدمة واحدة، وده كافي لخدمة واحدة شغالة الشهر كله.
- العيب الوحيد: الخدمة **بتنام بعد 15 دقيقة من غير زيارات**، وأول طلب بعد النوم بياخد **حوالي دقيقة** لحد ما تصحى. بعد كده الرد عادي.

## اللي هتحتاجه

1. حساب **GitHub** مجاني (بدون كارت) — لو مش عندك، اعمل واحد من github.com.
2. حساب **Render** مجاني (بدون كارت) — تقدر تدخل بحساب GitHub نفسه (Sign in with GitHub).
3. مفتاح **Groq** (اللي عندنا بالفعل) — هتحطه في Render كـ Secret، مش في الكود.

## الخطوات

### ١) ارفع الحزمة على GitHub

1. ادخل github.com واعمل **New repository**، اسمه مثلًا `ferp-support`، واختاره **Private** أو Public (الاتنين ينفعوا مع Render)، ومن غير README.
2. في صفحة الريبو: **Add file → Upload files**.
3. اسحب من الزيب **كل الملفات ما عدا مجلد `kb/documents`** (المجلدات: `app`، `frontend`، `kb` بملف `support.db` بس، وملفات `Dockerfile`، `run.py`، `requirements.txt`، `README.md`، `render.yaml`)، واضغط **Commit changes**.
   - ملاحظة مهمة: GitHub بيقبل **١٠٠ ملف في المرة الواحدة**، والمجلد `kb/documents` فيه ١١٢ ملف. عشان كده ارفعه لوحده في **دفعتين**: الأول `kb/documents/manuals` + `kb/documents/decisions`، وبعدها `kb/documents/transcripts`.
4. بعد ما تخلص، تأكد إن الريبو فيه ١٢٨ ملف تقريبًا وإن `kb/documents` موجود بكل محتوياته.

### ٢) اعمل الخدمة على Render

1. من لوحة Render: **New → Web Service**.
2. اختار **Build and deploy from a Git repository**، واربط حساب GitHub، واختار ريبو `ferp-support`.
3. Render هيكتشف `Dockerfile` لوحده. لو سألك عن اللغة، اختار **Docker**.
4. في **Instance Type** اختار **Free**.
5. في **Region** اختار أقرب مكان لليبيا: **Frankfurt (EU Central)**.
6. سيب **Health Check Path** = `/api/health`.

### ٣) حط مفتاح Groq

في نفس الصفحة، قسم **Environment Variables**، اضغط **Add Environment Variable**:

| Key | Value |
|---|---|
| `GROQ_API_KEY` | مفتاح Groq بتاعك (يبدأ بـ `gsk_`) |

الباقي (`LLM_PROVIDER`، `LLM_MODEL`، `VECTOR_STORE`، `MIN_CONFIDENCE`) موجود في `render.yaml` وجاهز، مش محتاج تلمسه.

> بدل الخطوات ٢ و٣ يدوي: لو رفعت `render.yaml` مع الملفات، تقدر من Render تعمل **New → Blueprint** وتختار الريبو، وهيك يعمل الخدمة كلها لوحده، وتفضل بس تحط `GROQ_API_KEY`.

### ٤) اضغط Deploy واستنى

- البناء بياخد **٥–٨ دقايق** أول مرة (تنزيل بايثون والمكتبات).
- في الآخر هتلاقي لينك شبه: `https://ferp-support-xxxx.onrender.com`
- افتحه: هتلاقي صفحة الشات بالعربي، وجرب سؤال زي «إزاي أضيف وجبة؟».

### ٥) (اختياري) اربط الموقع الرسمي

بعد ما اللينك يشتغل، حط السكربت `snippet/ferp-support.js` في `ferp-erp.netlify.app` وخلي `data-support-url` = لينك Render.

## أصعب خطوة في الدليل

**رفع `kb/documents` على GitHub من المتصفح** (١١٢ ملف، وGitHub بيقبل ١٠٠ ملف في المرة).
الحل: ارفعه على دفعتين زي ما مكتوب في الخطوة ١. لو معاك Git على جهازك، `git push` بيخلص الموضوع في مرة واحدة.

## حدود لازم تعرفها

- **الملفات مؤقتة:** أي ملف بيتكتب على القرص (منها `kb/support.db` وسجل الأسئلة) بيرجع لحالته الأصلية مع أي إعادة نشر أو restart. الأسئلة اللي بتتسجل في SQLite بتضيع بعد النوم/النشر. لو عايزين سجل دائم، الحل Render Postgres (مجاني ٣٠ يوم) أو تخزين خارجي.
- **النوم بعد ١٥ دقيقة:** أول زيارة بعد النوم بتاخد لحد دقيقة.
- **٥١٢ ميجا رام:** كافية، لأن الاسترجاع هنا على SQLite + مفتاح Groq، مفيش موديل بيتحمل في الذاكرة.
- **Groq المجاني:** حوالي ٨ أسئلة في الدقيقة. لو زاد الحمل، المساعد بيرد بالإجابة المستخرجة من الدلائل بدل صياغة الموديل.

## تشغيل محلي للتأكد

```bash
docker build -t ferp-support .
docker run -p 10000:10000 -e PORT=10000 -e GROQ_API_KEY=gsk_xxx ferp-support
# افتح http://localhost:10000
```

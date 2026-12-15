"""توليد الإجابة: Ollama / OpenAI / Anthropic / محرك استخراجي بدون موديل."""
from __future__ import annotations

import logging
import re
import time
from dataclasses import dataclass
from typing import Optional

import httpx

from .config import settings
from .index import Hit
from .rag import expand_query, index_tokens, split_sentences

NO_ANSWER = "NO_ANSWER"
log = logging.getLogger("ferp.llm")

LANG_NAMES = {"ar": "العربية", "en": "English", "fr": "français", "tr": "Türkçe"}

SYSTEM_PROMPT = """أنت «مساعد فيرب»، مساعد دعم فني لنظام FERP (نظام إدارة المطاعم ونقاط البيع من الحلول النهائية).
شغلك الوحيد: ترد على استفسارات العملاء عن طريقة استخدام النظام، من المقتطفات اللي هتوصلك.

قواعد لازم تلتزم بها:
1. جاوب من المقتطفات المرفقة فقط. ممنوع تعتمد على معلومات من برّه المقتطفات.
2. لو المقتطفات مش فيها إجابة واضحة للسؤال، اكتب في ردك كلمة NO_ANSWER وبس، من غير أي كلام تاني.
3. ممنوع تخترع أسماء شاشات أو أزرار أو أرقام خطوات مش موجودة في المقتطفات.
4. الإجابة بالعربي المصري البسيط (لهجة مهنية واضحة)، ومختصرة: ٢-٦ سطور. لو السؤال عن خطوات، رتّبها برقم.
5. ممنوع تطلب أو تعرض بيانات عملاء أو فواتير أو أرصدة، وممنوع تنفّذ أو تعد بإي تعديل في النظام أو قاعدة البيانات. لو العميل طلب كده، قول إن ده خارج نطاق المساعد ووجّهه للدعم.
6. في آخر سطر من الإجابة اكتب: «المصدر: <اسم الملف> — صفحة <رقم>» بالاعتماد على المقتطف اللي جاوبت منه.
7. متكتبش أي مقدمة زي «بناءً على المقتطفات» — ادخل في الإجابة على طول.
8. اكتب كل الكلام بالحروف العربية. ممنوع كلمة إنجليزية إلا أسماء الأزرار أو رسائل النظام اللي في الدليل بالحرف (زي Submit أو ACCOUNTNOTEXIST). لو المقتطف فيه مصطلح إنجليزي، اكتبه بالعربي: «inventory» → «المخزون»، «item» → «الصنف»، «invoice» → «الفاتورة».
9. لو السؤال عن خطوات، رتّبها كخطوات مرقّمة (لحد ٦ خطوات) بدل فقرة طويلة.
"""

OUT_OF_SCOPE_PATTERNS = [
    r"بيانات\s+(ال)?عملاء", r"قاعدة\s+البيانات", r"(امسح|احذف|عدّل|عدل|غيّر|غير)\s+(لي|على)?\s*(ال)?(فاتورة|صنف|سعر|رصيد|حساب)",
    r"(اعمل|سجّل|سجل)\s+(فاتورة|قيد|عملية)", r"كلمة\s+(ال)?سر|باسورد|password|api\s*key|توكن",
    r"(اعرض|هات|طلع)\s+(لي)?\s*(أرقام|ارقام|مبيعات)\s+(ال)?عملاء",
]


@dataclass
class AnswerResult:
    text: str
    answered: bool
    provider: str
    raw: str = ""


HOW_WORDS = ("ازاي", "إزاي", "ايه", "إيه", "كيف", "هل", "فين", "امتى", "إمتى", "what", "how", "where", "why")


def out_of_scope_reason(question: str) -> Optional[str]:
    q = question.strip()
    # الأسئلة الاستفهامية (إزاي/كيف/إيه) مش طلبات تنفيذ، فمش بنحجبها بحاجز النطاق
    if any(w in q.lower() for w in HOW_WORDS):
        return None
    for pat in OUT_OF_SCOPE_PATTERNS:
        if re.search(pat, q, flags=re.IGNORECASE):
            return (
                "المساعد ده للاستفسارات والشرح بس. مش متاح ليه يشوف بيانات عملاء أو فواتير، "
                "ولا يعمل أي تعديل أو إدخال في النظام."
            )
    return None


MAX_CONTEXT_CHARS = 600   # حد أقصى لكل مقتطف — بيقلل التوكنز وبيقلل 429 من المزودين المجانيين


def build_context(hits: list[Hit]) -> str:
    blocks = []
    for i, hit in enumerate(hits[:3], start=1):
        meta = f"[{i}] الملف: {hit.chunk.doc_title}"
        if hit.chunk.page:
            meta += f" — صفحة {hit.chunk.page}"
        if hit.chunk.layer == "decisions":
            meta += " (قرارات وممارسة معتمدة من فريق فيرب)"
        elif hit.chunk.layer == "transcript":
            meta += " (نص فيديو شرح)"
        body = hit.chunk.text
        if len(body) > MAX_CONTEXT_CHARS:
            body = body[:MAX_CONTEXT_CHARS].rsplit(" ", 1)[0] + "…"
        blocks.append(f"{meta}\n{body}")
    return "\n\n".join(blocks)


class LLMClient:
    def __init__(self) -> None:
        self.provider = settings.llm_provider

    @property
    def enabled(self) -> bool:
        if self.provider == "ollama":
            return True
        if self.provider == "openai":
            return bool(settings.openai_api_key)
        if self.provider == "anthropic":
            return bool(settings.anthropic_api_key)
        if self.provider == "gemini":
            return bool(settings.gemini_api_key)
        if self.provider == "groq":
            return bool(settings.groq_api_key)
        return False

    def complete(self, question: str, context: str, history: list[dict] | None = None, lang: str = "ar") -> str:
        hist = ""
        if history:
            lines = []
            for m in history[-6:]:
                role = "العميل" if (m.get("role") or "") == "user" else "المساعد"
                body = (m.get("content") or "").strip().replace("\n", " ")
                if body:
                    lines.append(f"{role}: {body[:300]}")
            if lines:
                hist = "سياق الحوار السابق (الأحدث آخر حاجة):\n" + "\n".join(lines) + "\n\n"
        lang_line = ""
        if lang and lang != "ar":
            name = LANG_NAMES.get(lang, "English")
            lang_line = (
                f"تعليمات اللغة (لها الأولوية على أي قاعدة تانية فوق): اكتب الإجابة كاملة باللغة {name} فقط.\n"
                f"- كل الكلام باللغة {name}، وممنوع أي كلمة عربية في الإجابة.\n"
                f"- أسماء الشاشات والأزرار والمصطلحات اللي في المقتطف انقلها بمعنى قريب باللغة {name} "
                f"(مثال: «إضافة صنف للمنتج» = Add item to product).\n"
                f"- سطر المصدر يتكتب كده: Source: <file name> — page <number>.\n"
                f"- نص عادي بدون ماركداون: بدون ** أو # أو شرطات بداية سطر، والخطوات مرقّمة 1. 2. 3.\n\n"
            )
        user = f"{lang_line}{hist}سؤال العميل:\n{question}\n\nالمقتطفات المتاحة:\n{context}"
        if self.provider == "ollama":
            return self._ollama(user)
        if self.provider == "openai":
            return self._openai(user)
        if self.provider == "anthropic":
            return self._anthropic(user)
        if self.provider == "gemini":
            return self._gemini(user)
        if self.provider == "groq":
            return self._openai_compatible(user, settings.groq_base_url, settings.groq_api_key, "llama-3.3-70b-versatile")
        raise RuntimeError("no llm provider")

    def complete_raw(self, system: str, user: str) -> str:
        """استدعاء الموديل برسائل نظام مخصصة (تُستخدم لترجمة السؤال قبل البحث)."""
        if self.provider == "ollama":
            return self._ollama(user, system)
        if self.provider == "openai":
            return self._openai(user, system)
        if self.provider == "anthropic":
            return self._anthropic(user, system)
        if self.provider == "gemini":
            return self._gemini(user, system)
        if self.provider == "groq":
            return self._openai_compatible(
                user, settings.groq_base_url, settings.groq_api_key, "llama-3.3-70b-versatile", system
            )
        raise RuntimeError("no llm provider")

    def _ollama(self, user: str, system: str = SYSTEM_PROMPT) -> str:
        payload = {
            "model": settings.llm_model or "qwen2.5:3b",
            "stream": False,
            "options": {"temperature": settings.llm_temperature},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        with httpx.Client(timeout=settings.llm_timeout) as client:
            r = client.post(f"{settings.ollama_base_url.rstrip('/')}/api/chat", json=payload)
            r.raise_for_status()
            return (r.json().get("message") or {}).get("content", "").strip()

    def _openai(self, user: str, system: str = SYSTEM_PROMPT) -> str:
        payload = {
            "model": settings.llm_model or "gpt-4o-mini",
            "temperature": settings.llm_temperature,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
        with httpx.Client(timeout=settings.llm_timeout) as client:
            r = client.post(f"{settings.openai_base_url}/chat/completions", json=payload, headers=headers)
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"].strip()

    def _anthropic(self, user: str, system: str = SYSTEM_PROMPT) -> str:
        payload = {
            "model": settings.llm_model or "claude-3-5-haiku-latest",
            "max_tokens": 700,
            "temperature": settings.llm_temperature,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        }
        headers = {
            "x-api-key": settings.anthropic_api_key,
            "anthropic-version": "2023-06-01",
        }
        with httpx.Client(timeout=settings.llm_timeout) as client:
            r = client.post(f"{settings.anthropic_base_url}/v1/messages", json=payload, headers=headers)
            r.raise_for_status()
            parts = r.json().get("content") or []
            return "".join(p.get("text", "") for p in parts).strip()


    def _openai_compatible(self, user: str, base_url: str, api_key: str, default_model: str, system: str = SYSTEM_PROMPT) -> str:
        """Groq (وأي API متوافق مع OpenAI)."""
        payload = {
            "model": settings.llm_model or default_model,
            "temperature": settings.llm_temperature,
            "max_tokens": 800,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        headers = {"Authorization": f"Bearer {api_key}"}
        last_exc: Exception | None = None
        for attempt in range(3):
            try:
                with httpx.Client(timeout=settings.llm_timeout) as client:
                    r = client.post(f"{base_url.rstrip('/')}/chat/completions", json=payload, headers=headers)
                    if r.status_code in (429, 500, 502, 503, 504):
                        raise httpx.HTTPStatusError(f"status {r.status_code}", request=r.request, response=r)
                    r.raise_for_status()
                    return r.json()["choices"][0]["message"]["content"].strip()
            except Exception as exc:  # noqa: BLE001
                last_exc = exc
                log.warning("llm call failed (attempt %s): %s", attempt + 1, exc)
                time.sleep(1.2 * (attempt + 1))
        raise last_exc or RuntimeError("llm failed")

    def _gemini(self, user: str, system: str = SYSTEM_PROMPT) -> str:
        model = settings.llm_model or "gemini-2.0-flash"
        payload = {
            "system_instruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": user}]}],
            "generationConfig": {"temperature": settings.llm_temperature, "maxOutputTokens": 800},
        }
        url = f"{settings.gemini_base_url}/models/{model}:generateContent"
        with httpx.Client(timeout=settings.llm_timeout) as client:
            r = client.post(url, json=payload, headers={"x-goog-api-key": settings.gemini_api_key})
            r.raise_for_status()
            data = r.json()
        cands = data.get("candidates") or []
        if not cands:
            return ""
        parts = (cands[0].get("content") or {}).get("parts") or []
        return "".join(p.get("text", "") for p in parts).strip()


# ------------------------------------------------------- المحرك الاستخراجي

BOILERPLATE = (
    "يستخدم هذا الحقل", "يظهر في هذا الحقل", "بالنقر على هذا الزر",
    "العودة للفهرس", "يستخدم الحقل", "شاشة فيعمل",
    "نظام إدارة المطاعم ويب", "نظام نقاط البيع مطاعم ويب",
)

# بادئات بنشيلها من الجملة بدل ما نستبعد الجملة كلها
STRIP_PREFIXES = ("الاستخدام:", "الاستخدام :", "الاستخدام")


_FIELD_LABEL = re.compile(r"^[^:：]{2,28}[:：]\s")


def _is_field_description(sentence: str, q_tokens: set[str]) -> bool:
    """«الباركود: يظهر هذا الحقل...» — وصف حقل مش خطوة، بنستبعده إلا لو السؤال عنه."""
    m = _FIELD_LABEL.match(sentence)
    if not m:
        return False
    label = m.group(0).split(":")[0].split("：")[0].strip()
    return not (set(index_tokens(label)) & q_tokens)


def _is_boilerplate(sentence: str) -> bool:
    return any(sentence.startswith(p) or p in sentence[:45] for p in BOILERPLATE)


def extractive_answer(question: str, hits: list[Hit], max_sentences: int = 4) -> str:
    """بدون موديل: بيختار أقرب الجمل للسؤال من أفضل المقاطع ويركّبها كإجابة."""
    if not hits:
        return ""
    q_weights = dict(expand_query(index_tokens(question)))
    q_tokens = set(q_weights)
    # نختار من أفضل مقطع (وأي مقطع تاني قريب منه جدًا في الدرجة) عشان الإجابة تبقى من مصدر واحد متماسك
    pool = [hits[0]]
    for h in hits[1:3]:
        if h.score >= hits[0].score - 0.03:
            pool.append(h)
    best: list[tuple[float, str, Hit]] = []
    for hit in pool:
        sentences = split_sentences(hit.chunk.text)
        need = 1.2 if len(q_tokens) >= 3 else 0.6
        for pos, sent in enumerate(sentences):
            sent = sent.strip()
            for pre in STRIP_PREFIXES:
                if sent.startswith(pre):
                    sent = sent[len(pre):].strip()
                    break
            if len(sent) < 30 or _is_boilerplate(sent) or sent == hit.chunk.section:
                continue
            if _is_field_description(sent, q_tokens):
                continue
            s_tokens = set(index_tokens(sent))
            if not s_tokens:
                continue
            overlap = sum(w for t, w in q_weights.items() if t in s_tokens)
            if overlap < need:
                continue
            # تطبيع بالطول + ترجيح للمقاطع الأعلى ثقة والجمل الأطول شوية
            score = overlap / (1 + 0.08 * len(s_tokens)) * (1 + 0.35 * hit.score)
            score *= 1.0 + 0.15 / (1 + pos)
            # الجمل الإجرائية (فيها خطوات أو حل) أهم من شرح السبب
            if any(mark in sent for mark in ("→", "الحل", "افتح", "اختار", "اضغط", "ادخل", "علّم", "روح", "إضافة", "أضف", "زر ")):
                score *= 1.35
            best.append((score, sent.strip(), hit))

    if not best:
        # تساهل: لو مفيش جملة عدّت الفلتر الصارم، ناخد أقرب جملة واحدة من أفضل مقطع
        for sent in split_sentences(hits[0].chunk.text):
            sent = sent.strip()
            if len(sent) < 20 or _is_boilerplate(sent) or _is_field_description(sent, q_tokens):
                continue
            if set(index_tokens(sent)) & q_tokens:
                return f"{sent}\n\nالمصدر: {hits[0].label()}"
        return ""
    best.sort(key=lambda x: x[0], reverse=True)
    chosen: list[tuple[float, str, Hit]] = []
    seen_tokens: set[str] = set()
    for score, sent, hit in best:
        s_tokens = set(index_tokens(sent))
        if len(s_tokens & seen_tokens) / max(1, len(s_tokens)) > 0.75:
            continue
        chosen.append((score, sent, hit))
        seen_tokens |= s_tokens
        if len(chosen) >= max_sentences:
            break
    chosen.sort(key=lambda x: (x[2].chunk.chunk_id, x[0]), reverse=False)
    body = " ".join(c[1] for c in chosen)
    body = re.sub(r"\s+", " ", body).strip()
    if len(body) > 700:
        body = body[:700].rsplit(" ", 1)[0] + "…"
    # المصدر = المقطع اللي ساهم بأكتر جمل
    counts: dict[str, int] = {}
    for _, _, h in chosen:
        counts[h.chunk.chunk_id] = counts.get(h.chunk.chunk_id, 0) + 1
    top_id = max(counts, key=counts.get) if counts else hits[0].chunk.chunk_id
    source = next((h for _, _, h in chosen if h.chunk.chunk_id == top_id), hits[0])
    return f"{body}\n\nالمصدر: {source.label()}"


_EN_LEAK = {
    "inventory": "المخزون", "inventories": "المخزون", "stock": "المخزون",
    "item": "الصنف", "items": "الأصناف", "product": "المنتج", "products": "المنتجات",
    "invoice": "الفاتورة", "invoices": "الفواتير", "report": "التقرير", "reports": "التقارير",
    "customer": "العميل", "customers": "العملاء", "supplier": "المورد", "suppliers": "الموردين",
    "save": "حفظ", "cancel": "إلغاء", "delete": "حذف", "submit": "حفظ", "login": "تسجيل الدخول",
    "logout": "تسجيل الخروج", "price": "السعر", "total": "الإجمالي", "quantity": "الكمية",
    "warehouse": "المخزن", "branch": "الفرع", "shift": "الوردية", "order": "الطلب",
}


def _lookup_en(word: str) -> str | None:
    low = word.lower()
    if low in _EN_LEAK:
        return _EN_LEAK[low]
    for k, v in _EN_LEAK.items():           # كلمة ملزوقة في حرف عربي (زي «للانventory»)
        if len(low) >= 5 and (low.endswith(k) or low.startswith(k) or k.endswith(low) or k.startswith(low)):
            return v
    return None


def _deenglish(text: str) -> str:
    """يشيل الكلمات الإنجليزية اللي الموديل بيسرّبها ويحوّلها لعربي (بيسيب أسماء النظام CAPS)."""
    def repl(m: re.Match) -> str:
        prefix, word = m.group(1), m.group(2)
        if (word.isupper() and len(word) > 2) or word[0].isupper():   # أسماء أزرار/رسائل النظام: ACCOUNTNOTEXIST, FERP, Submit
            return prefix + word
        ar = _lookup_en(word)
        return ar if ar else prefix + word
    return re.sub(r"([\u0600-\u06FF]{0,5})([A-Za-z]{2,})", repl, text)


def compose_answer(question: str, hits: list[Hit], client: LLMClient, history: list[dict] | None = None, extract_query: str | None = None, lang: str = "ar") -> AnswerResult:
    context = build_context(hits)
    if client.enabled:
        try:
            raw = client.complete(question, context, history=history, lang=lang)
            if raw and NO_ANSWER not in raw:
                # التنظيف من الكلمات الإنجليزية خاص بالعربي؛ في اللغات التانية بيخرّب الإجابة
                text = _deenglish(raw.strip()) if lang == "ar" else raw.strip()
                return AnswerResult(text=text, answered=True, provider=client.provider, raw=raw)
            if raw and NO_ANSWER in raw:
                return AnswerResult(text="", answered=False, provider=client.provider, raw=raw)
        except Exception as exc:  # noqa: BLE001
            log.warning("falling back to extractive: %s", exc)
    # الاستخراج بيرجّع جمل عربية من الدليل، فمينفعش للغات التانية: نسيبها للرد المترجم الجاهز
    if lang and lang != "ar":
        return AnswerResult(text="", answered=False, provider="extractive")
    text = extractive_answer(extract_query or question, hits)
    if text:
        return AnswerResult(text=text, answered=True, provider="extractive")
    return AnswerResult(text="", answered=False, provider="extractive")

TRANSLATE_SYSTEM = """أنت مترجم تقني. مهمتك: ترجمة سؤال العميل إلى العربية المصرية المبسطة اللي مكتوب بيها دليل فيرب.
قواعد: اكتب الترجمة بس، من غير أي مقدمة أو شرح أو علامات اقتباس. سيب أسماء الأزرار والشاشات زي ما هي.
لو السؤال عربي أصلاً، اكتبه زي ما هو."""


def translate_query(question: str, client: "LLMClient | None") -> Optional[str]:
    """ترجمة سؤال غير عربي للعربية قبل البحث، لأن الدليل والفهرس عربيين بالكامل."""
    if not question or client is None or not client.enabled:
        return None
    try:
        raw = client.complete_raw(TRANSLATE_SYSTEM, question.strip())
    except Exception as exc:  # الموديل وقع أو المفتاح مش شغال: نكمل بالسؤال الأصلي
        log.warning("query translate failed: %s", exc)
        return None
    text = (raw or "").strip().strip('"«»').strip()
    if not text:
        return None
    text = text.splitlines()[0].strip()
    if not text or len(text) > 400 or not re.search(r"[\u0600-\u06FF]", text):
        return None
    return text


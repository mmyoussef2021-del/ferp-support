"""التحويل لفريق الدعم الفني.

قواعد:
- أي طلب دعم/تواصل مع حد بشري => لينك الدعم المركزي في أول رد، من غير سؤال إذن.
- أي رد «مش عندي المعلومة» => بيحمل لينك الدعم معاه على طول.
- أي تأكيد (اه/ايوه/نعم/تمام/ماشي) في سياق الدعم => تحويل فوري.
- ممنوع نفس الرد بالحرف مرتين ورا بعض.

قناة الدعم هي نفس القناة المعتمدة على الموقع وفي الإعدادات:
SUPPORT_WHATSAPP / SUPPORT_PHONE / SUPPORT_EMAIL.
"""
from __future__ import annotations

import re

from .config import settings

# كلمات بتدل إن المحادثة بقت في سياق الدعم (بنستخدمها مع التأكيد)
CONTEXT_MARKERS = ("wa.me/", "tawk.to/", "فريق الدعم", "قنوات الدعم", "الدعم الفني")

_TARGETS = (
    r"(?:الدعم(?:\s+الفني)?|فريق\s+الدعم|حد\s+بشري|شخص\s+بشري|بني\s+آدم|"
    r"خدمة\s+العملاء|حد\s+من\s+الفريق|مهندس\s+الدعم)"
)
_VERBS = r"(?:تواصل|اتواصل|أتواصل|اتكلم|أتكلم|اكلم|أكلم|كلم|ابعت|أبعت|راسل|أراسل)"
_NOUNS = r"(?:رقم|لينك|رابط|إيميل|ايميل|تليفون|تلفون|هاتف|واتساب)"
_GAP = r"[^.!؟\n]{0,25}"

_AFFIRM = re.compile(
    r"^(?:اه|أه|أها|اها|ايوه|أيوه|ايوة|ايوا|نعم|نعم\s+بالتأكيد|تمام|تمم|ماشي|ماشى|طيب|"
    r"لو\s+سمحت|من\s+فضلك|اكيد|أكيد|طبعا|طبعاً|يلا|يس|yes|yep|ok|okay|اوكي|أوكي|اوك|أوك|"
    r"please|pls|بالتأكيد|اكيد\s+بالتأكيد)"
    r"[\s.!،,?؟…👍🙏]*$",
    re.IGNORECASE,
)
_EXPLICIT = re.compile(
    r"الدعم\s+الفني|فريق\s+الدعم|حد\s+بشري|خدمة\s+العملاء|"
    r"(?:فيه|في|عندي|عندنا|عندى)\s+مشكلة|مش\s+شغال|مش\s+بيعمل|البرنامج\s+واقف|النظام\s+واقف|"
    r"محتاج\s+حد\s+يساعدني|عايز\s+حد\s+يساعدني|محتاج\s+مساعدة\s+من\s+حد",
    re.IGNORECASE,
)
_PAIRS = re.compile(
    rf"(?:{_TARGETS}{_GAP}{_VERBS}|{_VERBS}{_GAP}{_TARGETS}|{_TARGETS}{_GAP}{_NOUNS}|{_NOUNS}{_GAP}{_TARGETS})",
    re.IGNORECASE,
)


def is_support_request(text: str) -> bool:
    """هل الرسالة طلب دعم/تواصل مع حد بشري (يتحوّل فورًا)؟"""
    q = (text or "").strip()
    if not q:
        return False
    if _EXPLICIT.search(q):
        return True
    return bool(_PAIRS.search(q))


def is_affirmative(text: str) -> bool:
    return bool(_AFFIRM.match((text or "").strip()))


def last_assistant(history: list[dict]) -> str:
    for m in reversed(history or []):
        if m.get("role") == "assistant":
            return (m.get("content") or "").strip()
    return ""


def in_support_context(history: list[dict]) -> bool:
    last = last_assistant(history)
    return any(mk in last for mk in CONTEXT_MARKERS)


def channels() -> list[tuple[str, str]]:
    """قنوات الدعم المعتمدة بالترتيب: الشات المباشر، الإيميل، واتساب، تليفون."""
    chat = (getattr(settings, "support_chat_url", "") or "").strip()
    email = (settings.support_email or "").strip()
    wa = re.sub(r"\D", "", settings.support_whatsapp or "")
    phone = (settings.support_phone or "").strip()
    out: list[tuple[str, str]] = []
    if chat.startswith("http"):
        out.append(("شات الدعم المباشر", chat))
    if email:
        out.append(("إيميل", f"mailto:{email}"))
    if wa:
        out.append(("واتساب", f"https://wa.me/{wa}"))
    if phone:
        tel = re.sub(r"[^\d+]", "", phone)
        if tel:
            out.append(("تليفون", f"tel:{tel}"))
    return out


_LINK_LABELS = {"شات الدعم المباشر": "افتح الشات", "واتساب": "واتساب فيرب"}

_HEADS = (
    "أكيد — ده فريق الدعم الفني في فيرب، كلّمهم على طول من هنا:",
    "تحت أمرك — دي قنوات فريق الدعم الفني في فيرب:",
    "تمام — فريق الدعم الفني بيتواصل معاك من القنوات دي:",
)
_TAILS = (
    "ابعتلهم سؤالك وهما هيكملوا معاك.",
    "قولهم إنك على فيرب وإيه المشكلة، وهما هيتابعوا معاك.",
    "لو واتساب مش متاح، جرّب التليفون أو الإيميل.",
)


def handoff_text(variant: int = 0) -> str:
    """رد التحويل: سطر قصير + لينك الدعم المركزي قابل للضغط."""
    ch = channels()
    if not ch:
        return "معلش، قناة الدعم مش متعرّفة عندي دلوقتي. افتح صفحة «اطلب دعم» من الموقع وهما هيتواصلوا معاك."
    v = variant % 3
    lines = [_HEADS[v]]
    for i, (label, url) in enumerate(ch):
        star = " (الأسرع)" if i == 0 else ""
        shown = _LINK_LABELS.get(label)
        if not shown:
            shown = url.split(":", 1)[1] if (url.startswith("mailto:") or url.startswith("tel:")) else label
        lines.append(f"• {label}{star}: [{shown}]({url})")
    lines.append(_TAILS[v])
    return "\n".join(lines)


def handoff_line() -> str:
    """سطر قصير فيه لينك الدعم — بيتحط تحت رد عادي."""
    ch = channels()
    if not ch:
        return "ولو تحب حد من الفريق، افتح صفحة «اطلب دعم» من الموقع."
    return f"ولو تحب فريق الدعم يتابع معاك: [{ch[0][0]}]({ch[0][1]})"


NOT_FOUND_LEAD = "معلش، مش عندي المعلومة دي في دلائل فيرب المتاحة ليّ."


def fallback_reply(extra: str = "") -> str:
    """رد «مش عندي المعلومة» — بيحمل لينك الدعم على طول، من غير سؤال إذن."""
    return NOT_FOUND_LEAD + (extra or "") + "\n\n" + handoff_text(0)


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", (t or "").strip())


def ensure_new(reply: str, history: list[dict]) -> str:
    """ممنوع نفس الرد بالحرف مرتين ورا بعض."""
    last = last_assistant(history)
    if not last or _norm(last) != _norm(reply):
        return reply
    for v in (1, 2):
        alt = handoff_text(v)
        if _norm(alt) != _norm(last):
            return alt
    return reply + "\n\n" + handoff_line()

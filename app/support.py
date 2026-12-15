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


_EXPLICIT_I18N = re.compile(
    r"\b(human|real person|live agent|contact support|reach support|speak to support|talk to support|"
    r"talk to (a )?(human|person|someone)|need (some )?help from (a )?person|"
    r"parler (à|a) (un )?(humain|quelqu'un|conseiller)|contacter le support|assistance humaine|"
    r"canl[ıi] destek|bir yetkili|temsilci|insan ile|destek ekibi)\b",
    re.IGNORECASE,
)


def is_support_request(text: str) -> bool:
    """هل الرسالة طلب دعم/تواصل مع حد بشري (يتحوّل فورًا)؟"""
    q = (text or "").strip()
    if not q:
        return False
    if _EXPLICIT.search(q) or _EXPLICIT_I18N.search(q):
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
    """قنوات الدعم المعتمدة بالترتيب: الشات المباشر، الإيميل، واتساب (نفس رقم التليفون)."""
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
    # التليفون بنفس رقم الواتساب، فمش بنكرره كسطر لوحده
    return out


_HEADS = (
    "أكيد — ده فريق الدعم الفني في فيرب، كلّمهم على طول من هنا:",
    "تحت أمرك — دي قنوات فريق الدعم الفني في فيرب:",
    "تمام — فريق الدعم الفني في فيرب بيتواصل معاك من القنوات دي:",
)
_TAILS = (
    "ابعتلهم سؤالك وهما هيكملوا معاك.",
    "قولهم إنك على فيرب وإيه المشكلة، وهما هيتابعوا معاك.",
    "لو الشات مش فاتح معاك، جرّب الإيميل أو الواتساب.",
)
NOT_FOUND_LEAD = "مش لاقي إجابة واضحة للسؤال ده في دلائل فيرب — دي قنوات فريق الدعم الفني:"


def _channel_lines() -> list[str]:
    """سطر لكل قناة: اسم قصير + لينك واحد، من غير تكرار."""
    lines = []
    for label, url in channels():
        if url.startswith("https://wa.me/"):
            lines.append(f"• واتساب أو تليفون: {url}")
        elif url.startswith("mailto:"):
            lines.append(f"• إيميل: {url[len('mailto:'):]}")
        else:
            lines.append(f"• {label}: {url}")
    return lines


def handoff_text(variant: int = 0) -> str:
    """رد التحويل: سطر قصير + لينك الدعم المركزي قابل للضغط (نص عادي، بدون ماركداون)."""
    ch = channels()
    if not ch:
        return "معلش، قناة الدعم مش متعرّفة عندي دلوقتي. افتح صفحة «اطلب دعم» من الموقع وهما هيتواصلوا معاك."
    v = variant % len(_HEADS)
    return "\n".join([_HEADS[v]] + _channel_lines() + [_TAILS[v]])


def handoff_line() -> str:
    """سطر قصير فيه لينك الدعم — بيتحط تحت رد عادي."""
    ch = channels()
    if not ch:
        return "ولو تحب حد من الفريق، افتح صفحة «اطلب دعم» من الموقع."
    return f"ولو تحب فريق الدعم يتابع معاك: {ch[0][1]}"


def fallback_reply(extra: str = "") -> str:
    """رد «مش لاقي إجابة» — بيحمل لينك الدعم على طول، رد واحد مباشر."""
    return "\n".join([NOT_FOUND_LEAD] + [l for l in (extra or "").split("\n") if l.strip()] + _channel_lines() + [_TAILS[0]])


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

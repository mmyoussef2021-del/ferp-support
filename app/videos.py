"""كتالوج فيديوهات موقع فيرب، ومطابقة سؤال العميل بالفيديو اللي يشرحه.

الفيديوهات بتتقرا من frontend/ferp/videos.json (بيتبني من قسم «شرح النظام» في
موقع فيرب). المطابقة كلمات مفتاحية + IDF + جذور عربية خفيفة، مش تخمين من
الموديل، عشان اللينك يطلع في الرد بشكل مضمون.
"""
from __future__ import annotations

import json
import logging
import math
import re
import threading
import unicodedata
from pathlib import Path

from .config import settings

log = logging.getLogger(__name__)

STOP = set(
    """من في على الى إلى عن مع او أو و ال اللي ده دي دا هو هي هما ان أن ما لا مش ايه إيه
    يعني ازاي إزاي كيف اعمل أعمل بتاع بتاعة عايز عاوز ممكن ازاى فين امتى متى ليه لماذا
    كده كدا كمان تاني تانى اول أول بعد قبل عند عندي عندى كل حاجه حاجة حاجات ثم حتى لحد
    لكن بس فيه فيها عليه عليها له لها بي بيه بيعمل جديد جديده معين معينه علي والي""".split()
)

# كلمات العملاء اللي مش بالضرورة في عنوان الفيديو
SYN: dict[str, list[str]] = {
    "موظف": ["موظفين", "بيانات", "هيكل", "ترميزات"],
    "راتب": ["رواتب", "احتساب", "فترات"],
    "رواتب": ["راتب", "احتساب"],
    "حضور": ["بصمه", "دوام", "تاخير"],
    "بصمه": ["حضور", "دوام"],
    "اجازه": ["اجازات", "اذونات", "مهام"],
    "اجازات": ["اجازه", "رسميه"],
    "سلفه": ["سلف", "اقساط"],
    "سلف": ["سلفه", "اقساط"],
    "طابع": ["طابعات", "اعدادات", "طباعه"],
    "طباعه": ["طابعات", "اعدادات"],
    "كول": ["سنتر", "كولر"],
    "سنتر": ["كول", "كولر"],
    "اوردر": ["اونلاين", "طلب"],
    "اونلاين": ["اوردر", "طلب", "زبون"],
    "طلب": ["طلبات", "اوردر"],
    "توصيل": ["منطقه", "سعر"],
    "شكاوي": ["شكاوى", "كولر", "تطبيق"],
    "كوبون": ["كوبونات", "سداد", "خصم"],
    "خصم": ["خصومات", "عملاء", "مجموعه"],
    "سعر": ["اسعار", "تسعير", "هامش"],
    "تكلفه": ["وصفه", "وجبه", "مكونات"],
    "وجبه": ["وجبات", "وصفه", "مكونات"],
    "وصفه": ["وجبه", "مكونات"],
    "مطبخ": ["شاشه", "تجهيز"],
    "طاولات": ["صالات", "كابتن"],
    "صاله": ["صالات", "طاولات"],
    "ورديه": ["فتح", "يوم"],
    "اقفال": ["يومي", "تقرير"],
    "تقارير": ["تقرير", "رقابيه", "كشوفات"],
    "حسابات": ["محاسبي", "دليل", "قيود"],
    "قيد": ["قيود", "يوميه"],
    "بنك": ["بنوك", "صناديق"],
    "عمله": ["عملات"],
    "نسخ": ["احتياطي"],
    "جرد": ["قائمه", "تسويه", "فرق"],
    "تسويه": ["جرد", "فرق"],
    "تحويل": ["استلام", "يدوي", "دوره"],
    "استلام": ["تحويل", "يدوي", "الي"],
    "مشتريات": ["فاتوره", "شراء", "مردود"],
    "صنف": ["اصناف", "كارت", "حركه"],
    "اصناف": ["صنف", "استيراد", "اكسل"],
    "اكسل": ["استيراد", "ملف"],
    "مخزون": ["مخزن", "مخزني", "رصيد"],
    "مخزن": ["مخزون", "مخزني"],
    "صرف": ["مصروف", "سند", "نثريه"],
    "مردود": ["مرتجع", "تامين", "مشتريات"],
}

_lock = threading.RLock()
_state: dict = {"catalog": None, "idf": None, "mtime": None}


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", str(text or ""))
    text = text.replace("\u0640", "")
    text = re.sub(r"[\u064B-\u0652\u0670]", "", text)
    for a, b in (("أ", "ا"), ("إ", "ا"), ("آ", "ا"), ("ى", "ي"), ("ة", "ه"), ("ؤ", "و"), ("ئ", "ي")):
        text = text.replace(a, b)
    text = re.sub(r"[\u060C\u061B\u061F\u066A-\u066D\u06D4\u200B-\u200F\u202A-\u202E]", " ", text)
    text = re.sub(r"[^\w\u0600-\u06FF\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def stem(word: str) -> str:
    w = word
    if w.startswith("ال") and len(w) > 4:
        w = w[2:]
    elif w.startswith("و") and len(w) > 4:
        w = w[1:]
    for suf in ("ات", "ين", "ون", "ها", "هم", "كم", "نا", "ه", "ي", "ك"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w


def tokens(text: str) -> list[str]:
    return [w for w in normalize(text).split() if len(w) > 1 and w not in STOP and not w.isdigit()]


def _base_forms(words: list[str]) -> set[str]:
    """الصيغ الأساسية للكلمة (نفسها + جذرها) — بتتطبّق على الكتالوج والسؤال."""
    out: set[str] = set()
    for w in words:
        out.add(w)
        out.add(stem(w))
    return out


def _expand_query(words: list[str]) -> tuple[set[str], set[str]]:
    """(مطابقات مباشرة, مطابقات بالمرادفات) لسؤال العميل."""
    direct = _base_forms(words)
    syn: set[str] = set()
    for w in words:
        for key in (stem(w), w):
            for cand in SYN.get(key, []):
                syn |= _base_forms([cand])
    return direct, syn - direct


def _catalog_path() -> Path:
    return Path(settings.frontend_dir) / "ferp" / "videos.json"


def _load() -> tuple[list[dict], dict[str, float]]:
    path = _catalog_path()
    try:
        mtime = path.stat().st_mtime
    except OSError:
        return [], {}
    with _lock:
        if _state["catalog"] is not None and _state["mtime"] == mtime:
            return _state["catalog"], _state["idf"]
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            videos = data.get("videos", []) if isinstance(data, dict) else list(data)
        except Exception as exc:  # noqa: BLE001
            log.warning("videos.json read failed: %s", exc)
            videos = []
        df: dict[str, int] = {}
        for v in videos:
            v["_title_tokens"] = _base_forms(tokens(v.get("title", "")))
            v["_section_tokens"] = _base_forms(tokens(v.get("section", "")))
            v["_tokens"] = v["_title_tokens"] | v["_section_tokens"]
            for t in v["_tokens"]:
                df[t] = df.get(t, 0) + 1
        n = max(len(videos), 1)
        idf = {t: math.log((n + 1) / (c + 0.5)) + 1.0 for t, c in df.items()}
        _state.update(catalog=videos, idf=idf, mtime=mtime)
        return videos, idf


def match(question: str, limit: int = 1, min_score: float = 5.5) -> list[dict]:
    """بيرجّع الفيديوهات اللي شرحها يخص السؤال (أعلى 1 افتراضيًا)."""
    videos, idf = _load()
    if not videos:
        return []
    qt = tokens(question)
    if not qt:
        return []
    direct, syn = _expand_query(qt)
    scored = []
    for v in videos:
        title_toks = v["_title_tokens"]
        section_toks = v["_section_tokens"]
        score = 0.0
        title_hits = 0
        for t in direct:
            if t in title_toks:
                score += idf.get(t, 0.0)
                title_hits += 1
            elif t in section_toks:
                score += 0.35 * idf.get(t, 0.0)
        for t in syn:
            if t in title_toks:
                score += 0.35 * idf.get(t, 0.0)
                title_hits += 1
            elif t in section_toks:
                score += 0.2 * idf.get(t, 0.0)
        if score <= 0 or title_hits == 0:
            continue
        title_tokens = tokens(v.get("title", ""))
        for i in range(len(qt) - 1):
            bigram = (qt[i], qt[i + 1])
            for j in range(len(title_tokens) - 1):
                if bigram == (title_tokens[j], title_tokens[j + 1]):
                    score += 1.2
                    break
        scored.append((score, v))
    if not scored:
        return []
    scored.sort(key=lambda x: x[0], reverse=True)
    best_score, best = scored[0]
    if best_score < min_score:
        return []
    out = [dict(best, score=round(best_score, 2))]
    if limit > 1 and len(scored) > 1:
        second_score, second = scored[1]
        if second_score >= best_score * 0.85 and second_score >= min_score:
            out.append(dict(second, score=round(second_score, 2)))
    return out


def as_source(video: dict) -> dict:
    return {
        "title": video.get("title", ""),
        "label": f"فيديو: {video.get('title', '')}",
        "section": video.get("section", ""),
        "layer": "video",
        "url": video.get("url", ""),
        "snippet": f"{video.get('section', '')} — {video.get('url', '')}",
        "page": None,
        "score": video.get("score", 0),
    }


BLOCK_HEAD = {
    "en": "🎬 A video that explains this on the FERP site:",
    "fr": "🎬 Une vidéo qui explique ce point sur le site FERP :",
    "tr": "🎬 Bu noktayı anlatan FERP videosu:",
}
_I18N_CACHE: dict[str, dict] = {}


def _i18n_titles(lang: str) -> dict:
    """id الفيديو -> (العنوان بلغة الواجهة، رقم الصفحة في نفس اللغة)."""
    if lang in _I18N_CACHE:
        return _I18N_CACHE[lang]
    out: dict = {}
    try:
        path = Path(settings.frontend_dir) / "ferp" / "videos_i18n.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for pos, v in enumerate(data.get(lang) or [], 1):
            if v.get("id"):
                out[v["id"]] = (v.get("title") or "", pos)
    except Exception as exc:  # noqa: BLE001
        log.warning("videos_i18n.json read failed: %s", exc)
    _I18N_CACHE[lang] = out
    return out


def reply_block(matches: list[dict], lang: str = "ar") -> str:
    """السطر اللي بيتضاف لآخر الرد."""
    if not matches:
        return ""
    if lang and lang != "ar":
        titles = _i18n_titles(lang)
        lines = ["", BLOCK_HEAD.get(lang, BLOCK_HEAD["en"])]
        for v in matches:
            hit = titles.get(v.get("id") or "")
            if not hit:
                continue
            title, pos = hit
            lines.append(f"• «{title}» — https://ferp-support.onrender.com/ferp/{lang}/videos/video-{pos}/")
        return "\n".join(lines) if len(lines) > 2 else ""
    lines = ["", "🎬 فيديو يشرح النقطة دي من موقع فيرب:"]
    for v in matches:
        lines.append(f"• «{v.get('title', '')}» — {v.get('url', '')}")
    return "\n".join(lines)

"""تنظيف النص العربي، التقطيع، استخراج النص من الملفات، وBM25."""
from __future__ import annotations

import io
import math
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

# ---------------------------------------------------------------- تطبيع عربي

_DIACRITICS = re.compile(r"[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]")
# ترقيم عربي وأرقام عربية — أهم باج: «؟» كان بيلزق في آخر الكلمة
_AR_PUNCT = "\u060C\u061B\u061F\u066A\u066B\u066C\u06D4\u060D\u00AB\u00BB\u2018\u2019\u201C\u201D\u061E\u066D"
_TATWEEL = "\u0640"

_AR_MAP = {
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ى": "ي", "ئ": "ي", "ؤ": "و",
    "ة": "ه",
    "گ": "ك", "ک": "ك", "ژ": "ز", "پ": "ب", "چ": "ج", "ڤ": "ف",
}

_LATIN_MAP = {
    "أ": "a",
}

STOPWORDS = {
    "من", "في", "على", "عن", "الي", "إلى", "الى", "او", "أو", "و", "ثم", "لكن",
    "هو", "هي", "هم", "هما", "انا", "أنا", "احنا", "انتم", "ماذا", "ايه", "إيه",
    "كيف", "ازاي", "إزاي", "ليه", "لماذا", "متي", "متى", "اين", "أين", "هل",
    "ما", "لا", "لم", "لن", "قد", "كان", "كانت", "يكون", "دي", "ده", "هذا",
    "هذه", "ذلك", "تلك", "التي", "الذي", "اللي", "مع", "بعد", "قبل", "كل",
    "اي", "أي", "عند", "عندي", "عندك", "منه", "فيه", "فيها", "لو", "ولا",
    "ممكن", "عايز", "عاوز", "عايزه", "عاوزة", "محتاج", "محتاجه", "حل", "حلول",
    "كيفية", "لكيفية", "طريقة", "تمام", "بس", "سمحت", "لو", "من فضلك", "بعد",
    "the", "a", "an", "of", "to", "in", "is", "are", "and", "or", "for",
    "how", "what", "why", "when", "where", "do", "does", "can", "i", "my",
}


def normalize(text: str) -> str:
    """تطبيع للبحث فقط: إزالة التشكيل وتوحيد الحروف."""
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text)
    text = text.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    text = text.translate(str.maketrans({c: " " for c in _AR_PUNCT}))
    text = text.replace(_TATWEEL, "")
    text = _DIACRITICS.sub("", text)
    out = []
    for ch in text:
        out.append(_AR_MAP.get(ch, ch))
    text = "".join(out)
    text = text.replace("ـ", "")
    text = re.sub(r"[^\w\s\u0600-\u06FF]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip().lower()


def tokens(text: str) -> list[str]:
    return [t for t in normalize(text).split() if t and t not in STOPWORDS and (len(t) > 1 or t.isdigit())]


def light_stem(token: str) -> str:
    """تجذيع خفيف: إزالة السوابق الشائعة فقط (ال، و، ب، ل) واللواحق (ات، ون، ين)."""
    for pre in ("وال", "بال", "كال", "فال", "ال"):
        if token.startswith(pre) and len(token) - len(pre) >= 3:
            token = token[len(pre):]
            break
    for suf in ("ات", "ون", "ين", "ها", "هم", "كم", "نا"):
        if token.endswith(suf) and len(token) - len(suf) >= 3:
            token = token[: -len(suf)]
            break
    return token


# مصطلحات العميل مقابل مصطلحات الدليل
SYNONYMS: dict[str, list[str]] = {
    "وجبه": ["وجبات", "صنف", "اصناف", "طبق", "منتج", "بيعه"],
    "وجبات": ["وجبه", "صنف", "اصناف"],
    "صنف": ["اصناف", "وجبه", "منتج", "ماده"],
    "اصناف": ["صنف", "وجبه", "مواد"],
    "منتج": ["صنف", "وجبه"],
    "اضافه": ["اضافه", "تعريف", "انشاء", "جديد", "اضيف"],
    "اضيف": ["اضافه", "تعريف", "انشاء", "جديد"],
    "اضف": ["اضافه", "تعريف", "انشاء"],
    "انشاء": ["اضافه", "تعريف", "جديد"],
    "تعريف": ["اضافه", "انشاء"],
    "ورديه": ["ورديات", "شيفت", "دوام"],
    "ورديات": ["ورديه", "شيفت"],
    "شيفت": ["ورديه", "ورديات"],
    "مخزون": ["مخزن", "مخازن", "رصيد", "كميه"],
    "مخزن": ["مخازن", "مخزون"],
    "مخازن": ["مخزن", "مخزون"],
    "كميه": ["كميات", "رصيد", "مخزون"],
    "صلاحيه": ["صلاحيات", "اذن", "اذونات", "تصريح", "مستخدم"],
    "صلاحيات": ["صلاحيه", "اذونات", "مستخدم"],
    "مستخدم": ["مستخدمين", "صلاحيات", "موظف"],
    "تقرير": ["تقارير", "كشف", "احصائيه", "استعراض"],
    "تقارير": ["تقرير", "كشوفات"],
    "عميل": ["عملاء", "زبون", "زباين"],
    "عملاء": ["عميل", "زبون"],
    "فاتوره": ["فواتير", "بيع", "ايصال"],
    "فاتورة": ["فواتير", "بيع"],
    "مورد": ["موردين", "مشتريات", "شراء"],
    "مشتريات": ["شراء", "مورد", "موردين"],
    "خصم": ["عرض", "عروض", "تخفيض"],
    "عرض": ["عروض", "خصم", "تخفيض"],
    "طباعه": ["طابعه", "طابعات", "طباعه"],
    "طابعه": ["طابعات", "طباعه", "طبع"],
    "اجازه": ["اجازات", "اذن", "غياب"],
    "راتب": ["رواتب", "مرتب", "مرتبات", "اجر"],
    "رواتب": ["راتب", "مرتبات", "اجور"],
    "قفل": ["اغلاق", "اقفال", "غلق", "اقفل"],
    "اغلاق": ["قفل", "اقفال", "غلق"],
    "اقفال": ["قفل", "اغلاق", "غلق"],
    "فتح": ["افتح", "مفتوح", "بدايه"],
    "تكلفه": ["تكاليف", "سعر", "هامش", "تسعير"],
    "سعر": ["اسعار", "تسعيره", "تسعير", "تكلفه"],
    "مبيعات": ["بيع", "مبيعات", "ايرادات"],
    "بصمه": ["حضور", "انصراف", "بصمات", "دوام"],
    "حضور": ["بصمه", "انصراف", "دوام"],
    "ترحيل": ["ترحل", "رحل", "مزامنه"],
    "مزامنه": ["مزامن", "ترحيل", "تحديث"],
    "موردين": ["مورد", "مشتريات"],
    "تسويه": ["تسويات", "جرد", "فرق"],
    "جرد": ["تسويه", "جرد"],
}


# مفردات العميل (عامية) → مصطلحات الدليل
import os as _os
_EXTRA_SYN = {
    "تصنيع": ["مصنع", "وصفه", "مكونات", "انتاج", "تصنع"],
    "مصنع": ["تصنيع", "وصفه", "مكونات", "انتاج"],
    "وصفه": ["مكونات", "تصنيع", "مصنع"],
    "ربط": ["تكوين", "اضافه", "ضم", "تعريف"],
    "ربطها": ["ربط", "تكوين"],
    "مكونات": ["وصفه", "تصنيع"],
}
if _os.getenv("SYN_EXT", "1") == "1":
    SYNONYMS.update(_EXTRA_SYN)

_HOWTO_RE = re.compile(r"إزاي|ازاي|ازاى|إزاى|كيف|أقدر|اقدر|أعمل|اعمل|خطوات|طريقه|طريقة|أضيف|اضيف|أربط|اربط|أقفل|اقفل")
_STEP_RE = re.compile(r"(?:^|\n)\s*(?:\d+[\.\)\-]|[\u0660-\u0669]+[\.\)])\s")
_ACTION_WORDS = ("نقر", "ضغط", "اختيا", "ادخال", "إدخال", "افتح", "انتقل", "حدد", "اضف", "أضف", "اذهب", "سجل")
_FIELD_RE = re.compile(r"يستخدم هذا (?:الحقل|العمود|الخيار)|هذا الحقل|هذا العمود|هذا الخيار")
_FOLLOWUP = ("يعني", "بتقول", "لسه", "طيب", "كمل", "وضح", "مش فاهم", "قصدك", "ايه ده", "ازاي ده")
# كلمات حشو في المتابعة بتضلّل البحث (زي «اه انت لسه بتقول») — بتتشال قبل الدمج
_FILLER = {
    "اه", "ايه", "إيه", "انت", "أنت", "انا", "أنا", "لسه", "بتقول", "بقول", "طيب", "يعني",
    "كده", "ده", "دي", "دا", "اي", "أي", "هخص", "يا", "باشا", "معلش", "تمام", "اوكي",
    "أوكي", "اوك", "ماشي", "خلاص", "بقي", "بقى", "كمان", "تاني", "تاني؟", "؟",
}


def is_howto(query: str) -> bool:
    return bool(_HOWTO_RE.search(query or ""))


def procedural_score(text: str) -> int:
    """كام إشارة «إجراء» في المقطع: خطوات مرقّمة + أفعال تنفيذ."""
    steps = len(_STEP_RE.findall(text or ""))
    actions = sum(1 for w in _ACTION_WORDS if w in (text or ""))
    return (2 if steps >= 2 else 1 if steps == 1 else 0) + actions


def field_desc_count(text: str) -> int:
    return len(_FIELD_RE.findall(text or ""))


def is_followup(question: str) -> bool:
    low = normalize(question or "")
    if len(tokens(low)) <= 3:
        return True
    return any(m in low for m in _FOLLOWUP)


def rewrite_query(question: str, history: list[dict] | None) -> tuple[str, bool]:
    """لو السؤال متابعة، نضمّه لآخر سؤال *مفيد* للمستخدم (ونتخطى المتابعات القصيرة ورا بعضها)."""
    if not is_followup(question):
        return question, False
    anchors: list[str] = []
    for m in reversed(history or []):
        if (m.get("role") or "") != "user":
            continue
        q = (m.get("content") or "").strip()
        if not q or len(tokens(normalize(q))) <= 3 or is_followup(q):
            continue
        anchors.append(q)
        if len(anchors) >= 2:
            break
    if not anchors:
        return question, False
    frag = " ".join(w for w in (question or "").split() if normalize(w).strip() not in _FILLER)
    frag = frag.strip()
    if not frag:
        return " ".join(reversed(anchors)), True
    return " ".join(reversed(anchors)) + " " + frag, True


def expand_query(tokens_in: list[str]) -> list[tuple[str, float]]:
    """توسيع الاستعلام بالمرادفات: الكلمة الأصلية وزنها 1، والمرادف 0.6."""
    out: dict[str, float] = {}
    for t in tokens_in:
        out[t] = max(out.get(t, 0.0), 1.0)
        for syn in SYNONYMS.get(t, []):
            st = light_stem(syn)
            out[st] = max(out.get(st, 0.0), 0.6)
    return list(out.items())


def index_tokens(text: str) -> list[str]:
    return [light_stem(t) for t in tokens(text)]


# ---------------------------------------------------------------- تقطيع

_SENT_SPLIT = re.compile(r"(?<=[\.\!\?؟।])\s+|\n{2,}")


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    doc_title: str
    layer: str          # manual | transcript | decisions
    page: int | None
    section: str
    text: str


def split_sentences(text: str) -> list[str]:
    parts = [p.strip() for p in _SENT_SPLIT.split(text) if p and p.strip()]
    return parts


def chunk_pages(
    pages: list[tuple[int, str]],
    doc_id: str,
    doc_title: str,
    layer: str,
    chunk_size: int = 700,
    overlap: int = 120,
) -> list[Chunk]:
    """يقطّع صفحات المستند مع الحفاظ على رقم الصفحة والعنوان الفرعي."""
    chunks: list[Chunk] = []
    for page_no, raw in pages:
        if layer == "transcript":
            raw = strip_transcript_noise(raw)
        text = clean_page_text(raw)
        if not text:
            continue
        sentences = split_sentences(text)
        buf: list[str] = []
        buf_len = 0
        section = guess_section(sentences) or page_title(text)
        idx = 0
        heading = ""

        def flush(with_overlap: bool = True) -> None:
            nonlocal buf, buf_len, idx
            if not buf:
                return
            body = " ".join(buf).strip()
            if len(body) > 40:
                chunks.append(
                    Chunk(
                        chunk_id=f"{doc_id}-p{page_no}-{idx}",
                        doc_id=doc_id,
                        doc_title=doc_title,
                        layer=layer,
                        page=page_no,
                        section=section,
                        text=body,
                    )
                )
                idx += 1
            if with_overlap and overlap > 0 and len(body) > overlap:
                tail = body[-overlap:]
                # نبدأ من أول جملة كاملة داخل التداخل، وإلا من أول كلمة كاملة
                m = re.search(r"[.\!\?\u061F]\s", tail)
                if m and m.end() < len(tail) - 20:
                    tail = tail[m.end():]
                else:
                    sp = tail.find(" ")
                    if 0 < sp < len(tail) - 20:
                        tail = tail[sp + 1:]
                tail = tail.strip()
                buf = [tail] if tail else []
                buf_len = len(tail)
            else:
                buf = []
                buf_len = 0

        for s in sentences:
            if layer in {"decisions", "transcript"} and looks_like_heading(s):
                # عنوان جديد = مقطع جديد، عشان كل موضوع يبقى لوحده (من غير تداخل مع القسم اللي قبله)
                flush(with_overlap=False)
                heading = s.strip("#> §").strip()
                section = heading
                buf = [heading]      # العنوان يفضل جوه المقطع عشان البحث يلاقيه
                buf_len = len(heading) + 1
                continue
            if buf_len + len(s) > chunk_size and buf:
                flush()
            buf.append(s)
            buf_len += len(s) + 1
        flush()
    return chunks


def strip_transcript_noise(text: str) -> str:
    """يشيل ترويسة التفريغ والتوقيتات ويخلّي النص نفسه."""
    out = []
    in_body = False
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("## النص"):
            in_body = True
            continue
        if line.startswith("#") or line.startswith("- ") or line.startswith("> "):
            continue
        if not in_body and (line.startswith("#") or ":" in line[:20]):
            continue
        line = re.sub(r"^\[\d{2}:\d{2}\]\s*", "", line)
        out.append(line)
    return "\n".join(out)


def looks_like_heading(line: str) -> bool:
    line = line.strip()
    if line.startswith("§"):
        return True
    if line.startswith("#"):
        return True
    if len(line) > 60:
        return False
    return bool(re.match(r"^[^\s]{3,}(\s+[^\s]+){0,6}$", line)) and not line.endswith((".", "،", "؟"))


def clean_page_text(text: str) -> str:
    if not text:
        return ""
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        # ترويسات الصفحة المتكررة في دليل فيرب
        if line.startswith("العودة للفهرس") or line in {"فهرس", "المحتويات", "فهرس المحتويات"}:
            continue
        if re.fullmatch(r"\d{1,3}", line):
            continue
        # سطور فهرس المحتويات (نقط متتابعة) — بتلوّث البحث
        dots = line.count(".")
        if dots >= 6 and dots / max(1, len(line)) > 0.25:
            continue
        if re.match(r"^(الفصل|الباب|القسم)\b.*\.{4,}", line):
            continue
        # علامات الماركداون: نحوّل العنوان لعلامة § عشان التقطيع يشوفه
        if re.match(r"^#{1,6}\s*", line):
            line = "§ " + re.sub(r"^#{1,6}\s*", "", line)
        line = re.sub(r"^>\s*", "", line)
        if line.startswith("- "):
            line = line[2:].strip()
        if not line:
            continue
        lines.append(line)
    text = "\n".join(lines)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def page_title(text: str) -> str:
    """اسم الشاشة في أول صفحة دليل (السطر اللي بعد اسم النظام وقبل «الاستخدام»)."""
    for line in text.splitlines():
        line = line.strip().strip("§").strip()
        if not line or len(line) < 4 or len(line) > 60:
            continue
        if line.startswith(("نظام ", "العودة", "الاستخدام", "فهرس", "•")):
            continue
        if line.endswith((".", "،", ":")) or "." in line:
            continue
        return line
    return ""


def guess_section(sentences: list[str]) -> str:
    for s in sentences[:3]:
        s = s.strip()
        if s.startswith(("الفصل", "الباب", "القسم")):
            return s[:120]
    return ""


# ---------------------------------------------------------------- استخراج

def extract_document(path: Path) -> tuple[list[tuple[int, str]], str]:
    """يرجع ([(رقم الصفحة, النص)], لغة تقديرية)."""
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _extract_pdf(path)
    if suffix in {".docx"}:
        return _extract_docx(path), "ar"
    if suffix in {".txt", ".md"}:
        text = path.read_text(encoding="utf-8", errors="ignore")
        return [(0, text)], _guess_lang(text)
    if suffix == ".doc":
        raise ValueError("صيغة .doc غير مدعومة — حوّلها إلى .docx أو .pdf")
    raise ValueError(f"صيغة غير مدعومة: {suffix}")


def _extract_pdf(path: Path) -> tuple[list[tuple[int, str]], str]:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    pages: list[tuple[int, str]] = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        pages.append((i, text))
    sample = " ".join(t for _, t in pages[:6])
    return pages, _guess_lang(sample)


def _extract_docx(path: Path) -> list[tuple[int, str]]:
    import docx

    doc = docx.Document(str(path))
    pages: list[tuple[int, str]] = []
    buf: list[str] = []
    page_no = 1
    for para in doc.paragraphs:
        buf.append(para.text)
        if len("\n".join(buf)) > 2500:
            pages.append((page_no, "\n".join(buf)))
            buf = []
            page_no += 1
    if buf:
        pages.append((page_no, "\n".join(buf)))
    return pages


def _guess_lang(text: str) -> str:
    arabic = len(re.findall(r"[\u0600-\u06FF]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return "ar" if arabic >= latin else "en"


# ---------------------------------------------------------------- BM25

class BM25:
    """BM25 بسيط على الذاكرة — كافي لعشرات الآلاف من المقاطع."""

    def __init__(self, corpus: list[list[str]], k1: float = 1.4, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.corpus = corpus
        self.n = len(corpus)
        self.doc_len = [len(d) for d in corpus]
        self.avgdl = (sum(self.doc_len) / self.n) if self.n else 0.0
        self.tf: list[dict[str, int]] = []
        self.df: dict[str, int] = {}
        for doc in corpus:
            counts: dict[str, int] = {}
            for t in doc:
                counts[t] = counts.get(t, 0) + 1
            self.tf.append(counts)
            for t in counts:
                self.df[t] = self.df.get(t, 0) + 1
        self.idf = {
            t: math.log(1 + (self.n - d + 0.5) / (d + 0.5)) for t, d in self.df.items()
        }

    def scores(self, query_tokens: Iterable[str]) -> list[float]:
        q = [t for t in query_tokens if t in self.idf]
        out = [0.0] * self.n
        if not q:
            return out
        for i in range(self.n):
            tf = self.tf[i]
            dl = self.doc_len[i] or 1
            s = 0.0
            for t in q:
                f = tf.get(t, 0)
                if not f:
                    continue
                s += self.idf[t] * (f * (self.k1 + 1)) / (
                    f + self.k1 * (1 - self.b + self.b * dl / self.avgdl)
                )
            out[i] = s
        return out

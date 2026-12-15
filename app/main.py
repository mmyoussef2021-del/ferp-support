"""FERP Support Assistant — FastAPI app."""
from __future__ import annotations

import shutil
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import logging

from . import db
from . import support as support_flow
from . import videos as video_catalog
from .config import BACKEND_DIR, BASE_DIR, settings
from .index import DOC_EXTS, KnowledgeIndex
from .llm import LLMClient, compose_answer, out_of_scope_reason, translate_query
from .rag import rewrite_query

log = logging.getLogger(__name__)

FRONTEND_DIR = settings.frontend_dir

state: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.ensure_schema()
    settings.ensure_dirs()
    index = KnowledgeIndex()
    if not index.has_documents() and settings.documents_dir.exists():
        index.rebuild()
    state["index"] = index
    state["llm"] = LLMClient()
    yield
    state.clear()


app = FastAPI(title="FERP Support Assistant", version="0.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

_hits: dict[str, list[float]] = {}


def _rate_limited(key: str) -> bool:
    now = time.time()
    window = _hits.setdefault(key, [])
    window[:] = [t for t in window if now - t < 60]
    if len(window) >= settings.rate_limit_per_minute:
        return True
    window.append(now)
    return False


def _index() -> KnowledgeIndex:
    idx = state.get("index")
    if idx is None:
        raise HTTPException(status_code=503, detail="الفهرس لسه بيقوم")
    return idx


def require_admin(x_admin_token: Optional[str] = Header(default=None)) -> None:
    if settings.admin_token and x_admin_token != settings.admin_token:
        raise HTTPException(status_code=401, detail="unauthorized")


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: Optional[str] = None
    channel: str = "web"
    lang: str = "ar"  # لغة واجهة الموقع: ar / en / fr / tr — الافتراضي عربي (توافق للخلف)


class ChatResponse(BaseModel):
    conversation_id: str
    message_id: str
    reply: str
    answered: bool
    confidence: float
    sources: list[dict] = []
    show_support: bool = False
    provider: str = ""
    latency_ms: int = 0


@app.get("/api/health")
def health():
    idx: KnowledgeIndex = state.get("index")
    return {
        "status": "ok",
        "knowledge": idx.stats() if idx else None,
        "llm_provider": settings.llm_provider,
        "llm_ready": bool(state.get("llm") and state["llm"].enabled),
        "min_confidence": settings.min_confidence,
        "stats": db.stats(),
    }


LANGS = ("ar", "en", "fr", "tr")
LANG_TEXT = {
    "en": {
        "not_found": "I could not find a confirmed answer to that in the FERP guides.",
        "handoff": "Sure — the support team can follow up with you.",
        "guard": "That question is outside what I can answer from the FERP guides.",
        "support": "Support chat: {chat}\nEmail: ferp@ultimate-eg.net\nWhatsApp / phone: +20 102 992 7423",
    },
    "fr": {
        "not_found": "Je n'ai pas trouvé de réponse confirmée dans les guides FERP.",
        "handoff": "Bien sûr — l'équipe support peut vous suivre.",
        "guard": "Cette question sort de ce que je peux traiter à partir des guides FERP.",
        "support": "Chat support : {chat}\nE-mail : ferp@ultimate-eg.net\nWhatsApp / téléphone : +20 102 992 7423",
    },
    "tr": {
        "not_found": "FERP rehberlerinde bu soruya kesin bir yanıt bulamadım.",
        "handoff": "Elbette — destek ekibi sizinle ilgilenebilir.",
        "guard": "Bu soru FERP rehberlerinden yanıtlayabileceğim alanın dışında.",
        "support": "Destek sohbeti: {chat}\nE-posta: ferp@ultimate-eg.net\nWhatsApp / telefon: +20 102 992 7423",
    },
}


def _lang(value: str | None) -> str:
    code = (value or "ar").strip().lower()[:2]
    return code if code in LANGS else "ar"


def _lang_reply(lang: str, kind: str) -> str | None:
    """نص جاهز بلغة الواجهة للردود اللي مش من الدليل (تحويل/تعذر/خارج النطاق)."""
    table = LANG_TEXT.get(lang)
    if not table:
        return None
    chat = settings.support_chat_url
    return "\n".join([table[kind], table["support"].format(chat=chat)])


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest, request: Request):
    started = time.time()
    client_ip = request.client.host if request.client else "unknown"
    if _rate_limited(client_ip):
        raise HTTPException(status_code=429, detail="طلبات كتير في وقت قصير، جرّب بعد دقيقة.")

    lang = _lang(req.lang)
    index = _index()
    conversation_id = req.conversation_id or db.create_conversation(req.channel, client_ip)
    if not db.conversation_exists(conversation_id):
        conversation_id = db.create_conversation(req.channel, client_ip)

    question = req.message.strip()
    # الدليل والفهرس عربيين: السؤال غير العربي بيترجم للعربية قبل البحث ومطابقة الفيديوهات،
    # والإجابة نفسها بتتكتب بلغة الواجهة (lang).
    ar_question = question
    if lang != "ar":
        translated = translate_query(question, state.get("llm"))
        if translated:
            ar_question = translated
            log.info("query translated (%s): %s -> %s", lang, question[:60], ar_question[:120])
    video_hits = video_catalog.match(ar_question)
    video_sources = [video_catalog.as_source(v) for v in video_hits]
    video_block = video_catalog.reply_block(video_hits, lang=lang)
    # سياق الحوار قبل تسجيل السؤال الحالي (عشان السؤال نفسه ميدخلش في التاريخ)
    history = db.recent_messages(conversation_id, 6)
    db.log_message(conversation_id, "user", question)

    # طلب التواصل مع فريق الدعم (أو «اه» على سؤال التحويل) => تحويل حقيقي بلينك شغال
    wants_human = support_flow.is_support_request(question)
    confirms_handoff = support_flow.is_affirmative(question) and (
        wants_human or support_flow.in_support_context(history)
    )
    if wants_human or confirms_handoff:
        reply_text = _lang_reply(lang, "handoff") or support_flow.ensure_new(support_flow.handoff_text(0), history)
        latency = int((time.time() - started) * 1000)
        mid = db.log_message(
            conversation_id, "assistant", reply_text, sources=[], confidence=1.0,
            answered=True, provider="support", latency_ms=latency,
        )
        return ChatResponse(
            conversation_id=conversation_id, message_id=mid, reply=reply_text,
            answered=True, confidence=1.0, sources=[], show_support=True,
            provider="support", latency_ms=latency,
        )

    blocked = out_of_scope_reason(question)
    if blocked:
        blocked = _lang_reply(lang, "guard") or support_flow.ensure_new(blocked, history)
        latency = int((time.time() - started) * 1000)
        mid = db.log_message(
            conversation_id, "assistant", blocked, sources=[], confidence=0.0,
            answered=False, provider="guard", latency_ms=latency,
        )
        db.log_unanswered(conversation_id, question, 0.0)
        return ChatResponse(
            conversation_id=conversation_id, message_id=mid, reply=blocked,
            answered=False, confidence=0.0, sources=[], show_support=True,
            provider="guard", latency_ms=latency,
        )

    if lang != "ar":
        search_query, was_followup = ar_question, False
    else:
        search_query, was_followup = rewrite_query(question, history)
    if was_followup:
        log.info("follow-up rewritten: %s -> %s", question[:60], search_query[:120])
    hits = index.search(search_query, k=settings.top_k)
    confidence = hits[0].score if hits else 0.0
    # لما موديل لغوي شغال، هو اللي يقرر «مش عندي المعلومة» من المقتطفات، فنخفف عتبة الاسترجاع
    threshold = 0.25 if (state.get("llm") and state["llm"].enabled) else settings.min_confidence
    sources = [h.as_source() for h in hits[:3]]

    if confidence < threshold:
        latency = int((time.time() - started) * 1000)
        reply_text = _lang_reply(lang, "not_found") or support_flow.ensure_new(support_flow.fallback_reply(video_block), history)
        all_sources = sources + video_sources
        mid = db.log_message(
            conversation_id, "assistant", reply_text, sources=all_sources,
            confidence=confidence, answered=False, provider="threshold", latency_ms=latency,
        )
        db.log_unanswered(conversation_id, question, confidence)
        return ChatResponse(
            conversation_id=conversation_id, message_id=mid, reply=reply_text,
            answered=False, confidence=round(confidence, 3), sources=all_sources,
            show_support=True, provider="threshold", latency_ms=latency,
        )

    result = compose_answer(question, hits, state["llm"], history=history, extract_query=search_query, lang=lang)
    latency = int((time.time() - started) * 1000)
    if not result.answered or not result.text:
        reply_text = _lang_reply(lang, "not_found") or support_flow.ensure_new(support_flow.fallback_reply(video_block), history)
        all_sources = sources + video_sources
        mid = db.log_message(
            conversation_id, "assistant", reply_text, sources=all_sources,
            confidence=confidence, answered=False, provider=result.provider, latency_ms=latency,
        )
        db.log_unanswered(conversation_id, question, confidence)
        return ChatResponse(
            conversation_id=conversation_id, message_id=mid, reply=reply_text,
            answered=False, confidence=round(confidence, 3), sources=all_sources,
            show_support=True, provider=result.provider, latency_ms=latency,
        )

    reply_text = support_flow.ensure_new(result.text + video_block, history)
    all_sources = sources + video_sources
    mid = db.log_message(
        conversation_id, "assistant", reply_text, sources=all_sources, confidence=confidence,
        answered=True, provider=result.provider, latency_ms=latency,
    )
    return ChatResponse(
        conversation_id=conversation_id, message_id=mid, reply=reply_text,
        answered=True, confidence=round(confidence, 3), sources=all_sources,
        show_support=False, provider=result.provider, latency_ms=latency,
    )


class FeedbackRequest(BaseModel):
    message_id: str
    value: str = Field(..., pattern="^(up|down)$")
    comment: str = ""


@app.post("/api/feedback")
def feedback(req: FeedbackRequest):
    db.log_feedback(req.message_id, req.value, req.comment)
    return {"ok": True}


class SupportRequest(BaseModel):
    conversation_id: Optional[str] = None
    name: str = ""
    phone: str = ""
    note: str = ""
    question: str = ""


@app.post("/api/support-request")
def support_request(req: SupportRequest):
    db.log_support_request(
        req.conversation_id or "", req.name, req.phone, req.note, req.question
    )
    return {
        "ok": True,
        "whatsapp": f"https://wa.me/{settings.support_whatsapp}",
        "phone": settings.support_phone,
        "email": settings.support_email,
    }


@app.get("/api/documents")
def documents(_: None = Depends(require_admin)):
    return {"documents": _index().documents(), "stats": _index().stats()}


@app.post("/api/documents")
async def upload_document(
    file: UploadFile = File(...),
    layer: str = Form("manual"),
    title: str = Form(""),
    _: None = Depends(require_admin),
):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in DOC_EXTS:
        raise HTTPException(status_code=400, detail=f"الصيغ المدعومة: {', '.join(sorted(DOC_EXTS))}")
    target_dir = settings.documents_dir / ("manuals" if layer == "manual" else layer)
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / (file.filename or f"doc{suffix}")
    with target.open("wb") as fh:
        shutil.copyfileobj(file.file, fh)
    info = _index().add_document(target, layer=layer, title=title or None)
    return {"ok": True, "document": info}


@app.post("/api/reindex")
def reindex(_: None = Depends(require_admin)):
    return _index().rebuild()


@app.get("/api/unanswered")
def unanswered(limit: int = 20, _: None = Depends(require_admin)):
    return {"unanswered": db.recent_unanswered(limit), "stats": db.stats()}


# ------------------------------------------------------------------ الواجهة
if FRONTEND_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR)), name="assets")

    ferp_dir = FRONTEND_DIR / "ferp"
    if ferp_dir.exists():
        # الجذر /ferp/ بيودّي على النسخة العربية
        @app.get("/ferp")
        @app.get("/ferp/")
        def ferp_root():
            return RedirectResponse(url="/ferp/ar/", status_code=301)

        # كل لغة على مسارها: /ferp/ar/ و /ferp/en/ و /ferp/fr/ و /ferp/tr/
        for _code in LANGS:
            _dir = ferp_dir / _code
            if _dir.exists():
                app.mount(f"/ferp/{_code}", StaticFiles(directory=str(_dir), html=True), name=f"ferp-{_code}")

        # أي لينك قديم تحت /ferp/ (من قبل تعدد اللغات) → 301 على المقابل العربي
        @app.get("/ferp/{rest:path}")
        def ferp_legacy(rest: str):
            tail = rest.lstrip("/")
            if tail.split("/", 1)[0] in LANGS:
                raise HTTPException(status_code=404)
            target = "/ferp/ar/" + tail
            if tail and not tail.endswith("/") and "." not in tail.rsplit("/", 1)[-1]:
                target += "/"
            return RedirectResponse(url=target, status_code=301)

    # المسار القديم للمعاينة (ferp-v2) بقى بيودّي مباشرة على النسخة العربية
    @app.get("/ferp-v2")
    def ferp_v2_root():
        return RedirectResponse(url="/ferp/ar/", status_code=301)

    @app.get("/ferp-v2/{rest:path}")
    def ferp_v2_redirect(rest: str):
        tail = rest.lstrip("/")
        target = "/ferp/ar/" + tail
        if tail and not tail.endswith("/") and "." not in tail.rsplit("/", 1)[-1]:
            target += "/"
        return RedirectResponse(url=target, status_code=301)

    @app.get("/")
    def root():
        return FileResponse(str(FRONTEND_DIR / "index.html"))

    @app.get("/manifest.webmanifest")
    def manifest():
        return JSONResponse(
            {
                "name": "مساعد فيرب",
                "short_name": "فيرب",
                "start_url": "/",
                "display": "standalone",
                "background_color": "#141A2E",
                "theme_color": "#F38121",
            }
        )

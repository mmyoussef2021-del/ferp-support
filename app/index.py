"""فهرس قاعدة المعرفة: SQLite كمصدر حقيقة + Chroma (أو pgvector) للمتجهات + BM25.

الفكرة:
- كل مقطع (chunk) محفوظ في SQLite مع مصدره ورقم صفحته.
- المتجهات تتحفظ في Chroma (الافتراضي) أو pgvector.
- البحث هجين: BM25 + متجهات، بيتجمّعوا بـ RRF.
- لو المتجهات مش متاحة (مفيش موديل)، البحث بيشتغل BM25 لوحده.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional

from .config import settings
from .rag import (  # noqa: F401
    BM25,
    Chunk,
    chunk_pages,
    expand_query,
    extract_document,
    field_desc_count,
    index_tokens,
    is_howto,
    procedural_score,
)

DOC_EXTS = {".pdf", ".docx", ".txt", ".md"}


# ------------------------------------------------------------------ التضمين

class BaseEmbedder:
    name = "base"
    dim = 0
    available = False

    def encode(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError


class HashEmbedder(BaseEmbedder):
    """تضمين محلي بدون أي اعتماديات: هاشنج لثلاثيات الحروف (char 3-grams).

    بيشتغل مع العربي كويس لأنه بيمسك الجذور والسوابق، ومفيد كوضع احتياطي
    لما مفيش موديل تضمين متاح.
    """

    name = "hash"

    def __init__(self, dim: int = 384) -> None:
        self.dim = dim
        self.available = True

    def encode(self, texts: list[str]) -> list[list[float]]:
        out = []
        for text in texts:
            vec = [0.0] * self.dim
            norm_text = " ".join(index_tokens(text))
            grams = [norm_text[i : i + 3] for i in range(max(1, len(norm_text) - 2))]
            if not grams:
                out.append(vec)
                continue
            for g in grams:
                h = int.from_bytes(hashlib.md5(g.encode("utf-8")).digest()[:4], "big")
                idx = h % self.dim
                sign = 1.0 if (h >> 31) & 1 else -1.0
                vec[idx] += sign
            n = math.sqrt(sum(v * v for v in vec)) or 1.0
            out.append([v / n for v in vec])
        return out


class LocalEmbedder(BaseEmbedder):
    """sentence-transformers متعدد اللغات — الافتراضي في Docker."""

    name = "local"

    def __init__(self) -> None:
        try:
            from sentence_transformers import SentenceTransformer

            self.model = SentenceTransformer(settings.embedding_model, device="cpu")
            self.dim = int(self.model.get_sentence_embedding_dimension() or settings.embedding_dim)
            self.available = True
        except Exception:  # pragma: no cover - بيحصل لو المكتبة مش منزلة
            self.model = None
            self.dim = settings.embedding_dim
            self.available = False

    def encode(self, texts: list[str]) -> list[list[float]]:
        if not self.available:
            raise RuntimeError("موديل التضمين المحلي غير متاح")
        vecs = self.model.encode(texts, normalize_embeddings=True, batch_size=16)
        return [list(map(float, v)) for v in vecs]


class OpenAIEmbedder(BaseEmbedder):
    name = "openai"

    def __init__(self) -> None:
        self.dim = settings.embedding_dim
        self.available = bool(settings.openai_api_key)

    def encode(self, texts: list[str]) -> list[list[float]]:
        import httpx

        headers = {"Authorization": f"Bearer {settings.openai_api_key}"}
        payload = {"model": settings.embedding_model or "text-embedding-3-small", "input": texts}
        with httpx.Client(timeout=60) as client:
            r = client.post(f"{settings.openai_base_url}/embeddings", json=payload, headers=headers)
            r.raise_for_status()
            data = r.json()["data"]
        return [d["embedding"] for d in data]


def build_embedder() -> BaseEmbedder:
    provider = settings.embedding_provider
    if provider == "openai":
        emb = OpenAIEmbedder()
        if emb.available:
            return emb
    elif provider == "local":
        emb = LocalEmbedder()
        if emb.available:
            return emb
        # fallback صامت لتفادي تعطّل الخدمة
        return HashEmbedder(settings.embedding_dim)
    return HashEmbedder(settings.embedding_dim)


# ------------------------------------------------------------------ المخزن المتجهي

class ChromaStore:
    kind = "chroma"

    def __init__(self) -> None:
        import chromadb

        settings.chroma_dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(settings.chroma_dir))
        self.col = self.client.get_or_create_collection(
            name=settings.chroma_collection,
            metadata={"hnsw:space": "cosine"},
        )

    def upsert(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        if not chunks:
            return
        self.col.upsert(
            ids=[c.chunk_id for c in chunks],
            documents=[c.text for c in chunks],
            embeddings=vectors,
            metadatas=[
                {
                    "doc_id": c.doc_id,
                    "doc_title": c.doc_title,
                    "layer": c.layer,
                    "page": int(c.page or 0),
                    "section": c.section or "",
                }
                for c in chunks
            ],
        )

    def search(self, vector: list[float], k: int) -> list[tuple[str, float]]:
        res = self.col.query(query_embeddings=[vector], n_results=max(1, k))
        ids = (res.get("ids") or [[]])[0]
        dists = (res.get("distances") or [[]])[0]
        out = []
        for cid, dist in zip(ids, dists):
            cos = 1.0 - float(dist)  # مسافة جيب التمام
            out.append((cid, max(0.0, cos)))
        return out

    def count(self) -> int:
        try:
            return int(self.col.count())
        except Exception:
            return 0

    def reset(self) -> None:
        try:
            self.client.delete_collection(settings.chroma_collection)
        except Exception:
            pass
        self.col = self.client.get_or_create_collection(
            name=settings.chroma_collection, metadata={"hnsw:space": "cosine"}
        )


class PgVectorStore:
    kind = "pgvector"

    def __init__(self) -> None:
        import psycopg

        self.conn = psycopg.connect(settings.pg_dsn, autocommit=True)
        with self.conn.cursor() as cur:
            cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS kb_chunks (
                    chunk_id TEXT PRIMARY KEY,
                    doc_id TEXT, doc_title TEXT, layer TEXT,
                    page INT, section TEXT, body TEXT,
                    embedding vector(%s)
                )
                """ % settings.embedding_dim
            )

    def upsert(self, chunks: list[Chunk], vectors: list[list[float]]) -> None:
        if not chunks:
            return
        with self.conn.cursor() as cur:
            for c, v in zip(chunks, vectors):
                cur.execute(
                    """INSERT INTO kb_chunks (chunk_id, doc_id, doc_title, layer, page, section, body, embedding)
                       VALUES (%s,%s,%s,%s,%s,%s,%s,%s::vector)
                       ON CONFLICT (chunk_id) DO UPDATE SET body=EXCLUDED.body, embedding=EXCLUDED.embedding""",
                    (c.chunk_id, c.doc_id, c.doc_title, c.layer, c.page, c.section, c.text, str(v)),
                )

    def search(self, vector: list[float], k: int) -> list[tuple[str, float]]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT chunk_id, 1 - (embedding <=> %s::vector) AS cos FROM kb_chunks ORDER BY embedding <=> %s::vector LIMIT %s",
                (str(vector), str(vector), k),
            )
            return [(row[0], max(0.0, float(row[1]))) for row in cur.fetchall()]

    def count(self) -> int:
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM kb_chunks")
            return int(cur.fetchone()[0])

    def reset(self) -> None:
        with self.conn.cursor() as cur:
            cur.execute("TRUNCATE kb_chunks")


class NullStore:
    kind = "none"

    def upsert(self, chunks, vectors) -> None:
        return None

    def search(self, vector, k) -> list[tuple[str, float]]:
        return []

    def count(self) -> int:
        return 0

    def reset(self) -> None:
        return None


def build_store():
    if settings.vector_store == "chroma":
        try:
            return ChromaStore()
        except Exception:
            return NullStore()
    if settings.vector_store == "pgvector" and settings.pg_dsn:
        try:
            return PgVectorStore()
        except Exception:
            return NullStore()
    return NullStore()


# ------------------------------------------------------------------ الفهرسة

@dataclass
class Hit:
    chunk: Chunk
    score: float        # 0..1 ثقة
    bm25: float
    vector: float
    coverage: float = 0.0   # تغطية موزونة بـIDF

    def as_source(self) -> dict:
        return {
            "title": self.chunk.doc_title,
            "page": self.chunk.page,
            "layer": self.chunk.layer,
            "section": self.chunk.section,
            "snippet": self.chunk.text[:280],
            "score": round(self.score, 3),
            "label": self.label(),
        }

    def label(self) -> str:
        if self.chunk.layer == "transcript":
            return f"فيديو: {self.chunk.doc_title}"
        if self.chunk.page:
            return f"{self.chunk.doc_title} — ص {self.chunk.page}"
        return self.chunk.doc_title


class KnowledgeIndex:
    def __init__(self) -> None:
        settings.ensure_dirs()
        self._lock = threading.RLock()
        self.db_path = settings.sqlite_path
        self._init_db()
        self.embedder = build_embedder()
        self.store = build_store()
        self.chunks: list[Chunk] = []
        self.bm25: Optional[BM25] = None
        self.load()

    # ---------------- SQLite
    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS chunks (
                    chunk_id TEXT PRIMARY KEY,
                    doc_id TEXT, doc_title TEXT, layer TEXT,
                    page INTEGER, section TEXT, body TEXT,
                    tokens TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    doc_id TEXT PRIMARY KEY, title TEXT, layer TEXT, filename TEXT,
                    pages INTEGER, language TEXT, chunks INTEGER,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def documents(self) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("SELECT * FROM documents ORDER BY layer, title").fetchall()
        return [dict(r) for r in rows]

    def has_documents(self) -> bool:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute("SELECT count(*) FROM documents").fetchone()
        return bool(row and row[0])

    # ---------------- التحميل
    def load(self) -> None:
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    "SELECT chunk_id, doc_id, doc_title, layer, page, section, body, tokens FROM chunks"
                ).fetchall()
            self.chunks = [
                Chunk(
                    chunk_id=r["chunk_id"],
                    doc_id=r["doc_id"],
                    doc_title=r["doc_title"],
                    layer=r["layer"],
                    page=r["page"],
                    section=r["section"] or "",
                    text=r["body"],
                )
                for r in rows
            ]
            corpus = [json.loads(r["tokens"]) for r in rows]
            self.bm25 = BM25(corpus) if corpus else None
            self._by_id = {c.chunk_id: c for c in self.chunks}

    # ---------------- إضافة مستند
    def add_document(self, path: Path, layer: str, title: Optional[str] = None) -> dict:
        pages, lang = extract_document(path)
        doc_title = title or path.stem
        doc_id = re.sub(r"[^0-9A-Za-z_\u0600-\u06FF-]+", "-", path.stem)[:80] + "-" + hashlib.md5(
            str(path).encode("utf-8")
        ).hexdigest()[:6]
        chunks = chunk_pages(
            pages,
            doc_id=doc_id,
            doc_title=doc_title,
            layer=layer,
            chunk_size=settings.chunk_size,
            overlap=settings.chunk_overlap,
        )
        if not chunks:
            raise ValueError("المستند فاضي أو مفيش نص قابل للاستخراج")

        vectors: list[list[float]] = []
        if self.embedder.available:
            vectors = self.embedder.encode([c.text for c in chunks])

        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM chunks WHERE doc_id = ?", (doc_id,))
                conn.executemany(
                    """INSERT OR REPLACE INTO chunks (chunk_id, doc_id, doc_title, layer, page, section, body, tokens)
                       VALUES (?,?,?,?,?,?,?,?)""",
                    [
                        (
                            c.chunk_id, c.doc_id, c.doc_title, c.layer, c.page, c.section,
                            c.text,
                            json.dumps(
                                index_tokens(c.text)
                                + index_tokens(c.section) * 2      # تعزيز عنوان القسم
                                + index_tokens(c.doc_title),       # تعزيز اسم المستند
                                ensure_ascii=False,
                            ),
                        )
                        for c in chunks
                    ],
                )
                conn.execute(
                    """INSERT OR REPLACE INTO documents (doc_id, title, layer, filename, pages, language, chunks)
                       VALUES (?,?,?,?,?,?,?)""",
                    (doc_id, doc_title, layer, path.name, len(pages), lang, len(chunks)),
                )
                conn.commit()
            if vectors:
                self.store.upsert(chunks, vectors)
        self.load()
        return {
            "doc_id": doc_id,
            "title": doc_title,
            "layer": layer,
            "pages": len(pages),
            "chunks": len(chunks),
            "language": lang,
        }

    def rebuild(self, documents_dir: Optional[Path] = None) -> dict:
        root = documents_dir or settings.documents_dir
        results = []
        with self._lock:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("DELETE FROM chunks")
                conn.execute("DELETE FROM documents")
                conn.commit()
            self.store.reset()
        for path in sorted(root.rglob("*")):
            if path.suffix.lower() not in DOC_EXTS:
                continue
            layer = self._layer_for(path)
            try:
                results.append(self.add_document(path, layer=layer))
            except Exception as exc:  # noqa: BLE001
                results.append({"file": str(path), "error": str(exc)})
        return {"documents": results, "total": len(results)}

    @staticmethod
    def _layer_for(path: Path) -> str:
        parts = [p.lower() for p in path.parts]
        if "decisions" in parts:
            return "decisions"
        if "transcripts" in parts:
            return "transcript"
        if "manuals" in parts:
            return "manual"
        return "manual"

    # ---------------- البحث
    def search(self, query: str, k: Optional[int] = None) -> list[Hit]:
        k = k or settings.top_k
        howto = is_howto(query)
        base_tokens = index_tokens(query)
        expanded = expand_query(base_tokens)
        # BM25 بيتشغل على الكلمات الأصلية + المرادفات (المرادفات بتوسّع الاسترجاع)
        bm25_query = list({t for t, _ in expanded})
        idf = self.bm25.idf if self.bm25 else {}

        bm25_scores: dict[str, float] = {}
        if self.bm25 and bm25_query:
            raw = self.bm25.scores(bm25_query)
            for chunk, sc in zip(self.chunks, raw):
                if sc > 0:
                    bm25_scores[chunk.chunk_id] = sc

        vec_scores: dict[str, float] = {}
        if self.embedder.available and self.store.kind != "none":
            try:
                qv = self.embedder.encode([query])[0]
                for cid, cos in self.store.search(qv, max(k * 3, 10)):
                    vec_scores[cid] = cos
            except Exception:
                vec_scores = {}

        fused: dict[str, float] = {}
        for rank, (cid, _s) in enumerate(
            sorted(bm25_scores.items(), key=lambda kv: kv[1], reverse=True)[: k * 6]
        ):
            fused[cid] = fused.get(cid, 0.0) + settings.bm25_weight / (60 + rank + 1)
        for rank, (cid, _s) in enumerate(
            sorted(vec_scores.items(), key=lambda kv: kv[1], reverse=True)[: k * 6]
        ):
            fused[cid] = fused.get(cid, 0.0) + settings.vector_weight / (60 + rank + 1)

        hits: list[Hit] = []
        for cid, _rrf in sorted(fused.items(), key=lambda kv: kv[1], reverse=True)[: max(k * 3, 12)]:
            chunk = self._by_id.get(cid)
            if not chunk:
                continue
            b = bm25_scores.get(cid, 0.0)
            v = vec_scores.get(cid, 0.0)
            lexical = _bm25_confidence(b)
            doc_tokens = set(index_tokens(chunk.text))
            cov = _weighted_coverage(expanded, doc_tokens, idf)
            sent_cov = _weighted_sentence_coverage(expanded, chunk.text, idf)
            conf = 0.40 * lexical + 0.22 * cov + 0.38 * sent_cov
            # مكافأة العنوان/القسم بشرط إن المقطع نفسه له صلة
            if chunk.section and cov >= 0.25:
                conf = min(1.0, conf + 0.18 * _weighted_coverage(expanded, set(index_tokens(chunk.section)), idf))
            # ترجيح المقاطع الإجرائية في أسئلة «إزاي/أقدر/أعمل»، وتخفيض وصف الحقول
            if howto and cov >= 0.30 and _PROC_BOOST and len(base_tokens) >= 4:
                p = procedural_score(chunk.text)
                if p >= 3:
                    conf = min(1.0, conf + 0.10)
                elif p == 2:
                    conf = min(1.0, conf + 0.05)
                if field_desc_count(chunk.text) >= 3:
                    conf = max(0.0, conf - 0.06)
            if chunk.layer == "transcript":
                conf *= 0.88
            if chunk.layer == "decisions" and cov >= 0.5:
                conf = min(1.0, conf * 1.08 + 0.02)
            hits.append(Hit(chunk=chunk, score=conf, bm25=b, vector=v, coverage=cov))

        hits.sort(key=lambda h: h.score, reverse=True)
        # التفريغات تدخل بس لو فعلاً أقوى من أفضل مقطع دليل/قرار (بهامش)، وبحد أقصى مقطعين
        best_authoritative = next((h.score for h in hits if h.chunk.layer != "transcript"), 0.0)
        trimmed: list[Hit] = []
        transcripts = 0
        for h in hits:
            if h.chunk.layer == "transcript":
                if transcripts >= 2 or h.score < best_authoritative * 1.05:
                    continue
                transcripts += 1
            trimmed.append(h)
            if len(trimmed) >= k:
                break
        return trimmed

    def stats(self) -> dict:
        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute("SELECT layer, count(*) FROM chunks GROUP BY layer").fetchall()
        return {
            "chunks": len(self.chunks),
            "documents": len(self.documents()),
            "by_layer": {r[0]: r[1] for r in rows},
            "embedder": self.embedder.name,
            "embedder_available": self.embedder.available,
            "vector_store": self.store.kind,
            "vector_count": self.store.count(),
        }


_PROC_BOOST = __import__('os').getenv('PROC_BOOST', '1') == '1'

_SENT_SPLIT_RE = re.compile(r"(?<=[\.\!\?\u061F])\s+|\n+")


def _phrase_coverage(q_tokens: list[str], text: str) -> float:
    """نسبة ثنائيات كلمات السؤال اللي بتظهر جنب بعضها في المقطع (تطابق عبارة)."""
    if len(q_tokens) < 2:
        return 0.0
    doc = index_tokens(text)
    doc_bigrams = {f"{doc[i]} {doc[i + 1]}" for i in range(len(doc) - 1)}
    q_bigrams = [f"{q_tokens[i]} {q_tokens[i + 1]}" for i in range(len(q_tokens) - 1)]
    if not q_bigrams:
        return 0.0
    hits = sum(1 for bg in q_bigrams if bg in doc_bigrams)
    return hits / len(q_bigrams)


def _weighted_coverage(expanded: list[tuple[str, float]], doc_tokens: set[str], idf: dict) -> float:
    """نسبة كلمات السؤال المهمة (موزونة بـIDF) اللي موجودة في المقطع."""
    if not expanded:
        return 0.0
    total = 0.0
    matched = 0.0
    for tok, w in expanded:
        weight = w * max(idf.get(tok, 1.0), 0.2)
        total += weight
        if tok in doc_tokens:
            matched += weight
    return matched / total if total else 0.0


def _weighted_sentence_coverage(expanded: list[tuple[str, float]], text: str, idf: dict) -> float:
    if not expanded:
        return 0.0
    best = 0.0
    for sent in _SENT_SPLIT_RE.split(text):
        if not sent or len(sent) < 15:
            continue
        cov = _weighted_coverage(expanded, set(index_tokens(sent)), idf)
        if cov > best:
            best = cov
    return best


def _best_sentence_coverage(q_tokens: list[str], text: str) -> float:
    """أعلى تغطية لكلمات السؤال في جملة واحدة داخل المقطع."""
    if not q_tokens:
        return 0.0
    best = 0.0
    for sent in _SENT_SPLIT_RE.split(text):
        if not sent or len(sent) < 15:
            continue
        cov = _coverage(q_tokens, sent)
        if cov > best:
            best = cov
    return best


def _coverage(q_tokens: list[str], text: str) -> float:
    """نسبة كلمات السؤال (المهمة) اللي موجودة في المقطع."""
    if not q_tokens:
        return 0.0
    doc = set(index_tokens(text))
    hit = sum(1 for t in q_tokens if t in doc)
    return hit / len(q_tokens)


def _bm25_confidence(score: float) -> float:
    """تحويل درجة BM25 الخام إلى ثقة 0..1 (منحنى تشبّع)."""
    if score <= 0:
        return 0.0
    return score / (score + 7.0)

"""قياس استرجاع فقط (من غير LLM): هل المصدر الصح موجود في أعلى ٣ مقاطع؟

الاستخدام:
    python3 scripts/measure.py --base-url http://127.0.0.1:8020 \
        --bank docs/questions-real.json --out /tmp/m_real.json
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def ask(base_url: str, message: str, conversation_id: str | None) -> dict:
    body = {"message": message}
    if conversation_id:
        body["conversation_id"] = conversation_id
    req = urllib.request.Request(
        base_url.rstrip("/") + "/api/chat",
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.loads(r.read().decode("utf-8"))


def page_numbers(label: str) -> list[int]:
    m = re.search(r"ص\s*([0-9\u0660-\u0669]+)(?:\s*-\s*([0-9\u0660-\u0669]+))?", label)
    if not m:
        return []
    def num(s):
        return int("".join(str("٠١٢٣٤٥٦٧٨٩".index(ch)) if ch in "٠١٢٣٤٥٦٧٨٩" else ch for ch in s))
    a = num(m.group(1))
    b = num(m.group(2)) if m.group(2) else a
    return list(range(min(a, b), max(a, b) + 1))


def _to_int(s: str) -> int:
    return int("".join(str("٠١٢٣٤٥٦٧٨٩".index(ch)) if ch in "٠١٢٣٤٥٦٧٨٩" else ch for ch in s))


def expected_pages(expected: str) -> list[int]:
    out: set[int] = set()
    text = expected or ""
    for m in re.finditer(r"([0-9\u0660-\u0669]+)\s*-\s*([0-9\u0660-\u0669]+)", text):
        a, b = _to_int(m.group(1)), _to_int(m.group(2))
        out.update(range(min(a, b), max(a, b) + 1))
    for m in re.finditer(r"ص\s*([0-9\u0660-\u0669]+)", text):
        out.add(_to_int(m.group(1)))
    return sorted(out)


def judge(expected: str, sources: list[dict], reply: str) -> tuple[bool, str]:
    pages = expected_pages(expected)
    labels = [s.get("label") or "" for s in sources]
    if pages:
        for label in labels:
            got = page_numbers(label)
            if got and set(got) & set(pages):
                return True, "page"
        # تسامح ±٢ حوالين المدى
        for label in labels:
            got = page_numbers(label)
            if got and min(abs(g - p) for g in got for p in pages) <= 2:
                return True, "near"
        return False, "miss"
    topic = (expected or "").split("—")[-1].strip()
    key = re.sub(r"[^\u0600-\u06FF0-9A-Za-z ]", " ", topic).split()
    key = [k for k in key if len(k) > 2]
    blob = " ".join(labels) + " " + (reply or "")
    if key and any(k in blob for k in key):
        return True, "topic"
    return False, "miss"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:8020")
    ap.add_argument("--bank", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    bank = json.loads((ROOT / args.bank).read_text(encoding="utf-8")) if not args.bank.startswith("/") else json.loads(Path(args.bank).read_text(encoding="utf-8"))
    questions = bank["questions"] if isinstance(bank, dict) else bank

    rows = []
    for q in questions:
        d = ask(args.base_url, q["question"], None)
        sources = d.get("sources") or []
        ok, how = judge(q.get("expected_source", ""), sources, d.get("reply", ""))
        rows.append({
            "id": q["id"], "question": q["question"],
            "expected": q.get("expected_source", ""),
            "sources": [s.get("label") for s in sources[:3]],
            "top_snippet": (sources[0].get("snippet") if sources else "") or "",
            "hit_at_3": ok, "how": how,
            "answered": d.get("answered"), "confidence": d.get("confidence"),
            "provider": d.get("provider"),
            "reply": (d.get("reply") or "")[:400],
        })

    import re as _re
    _ACTION = ("نقر", "ضغط", "اختيا", "ادخال", "إدخال", "افتح", "انتقل", "حدد", "اضف", "أضف", "اذهب", "سجل")
    _FIELD = _re.compile(r"يستخدم هذا (?:الحقل|العمود|الخيار)|هذا الحقل|هذا العمود|هذا الخيار")
    proc_top1 = sum(
        1 for r in rows
        if sum(1 for w in _ACTION if w in r["top_snippet"]) >= 2 and len(_FIELD.findall(r["top_snippet"])) < 3
    )
    total = len(rows)
    hits = sum(1 for r in rows if r["hit_at_3"])
    answered = sum(1 for r in rows if r["answered"])
    summary = {"bank": args.bank, "total": total, "hit_at_3": hits,
               "hit_rate": round(hits / total, 3) if total else 0,
               "answered": answered, "proc_top1": proc_top1,
               "proc_rate": round(proc_top1 / total, 3) if total else 0}
    Path(args.out).write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))
    for r in rows:
        if not r["hit_at_3"]:
            print("MISS", r["id"], r["question"][:40], "| got:", r["sources"][:2])
    return 0


if __name__ == "__main__":
    sys.exit(main())

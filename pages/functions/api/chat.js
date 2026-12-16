import KB from "../_kb.json";
import VIDEOS from "../_videos.json";

const GROQ_URL = "https://api.groq.com/openai/v1/chat/completions";
const MODELS = ["openai/gpt-oss-20b", "llama-3.3-70b-versatile"];
const MAX_Q = 500;
const MAX_BODY = 4000;
const SITE = "https://ferp-support.pages.dev";

const T = {
  ar: {
    nf: "معلش، مش لاقي إجابة مؤكدة للسؤال ده في صفحات الموقع.",
    sup: "فريق الدعم يجاوبك: واتساب/تليفون +20 102 992 7423، بريد ferp@ultimate-eg.net، أو شات الدعم.",
    long: "السؤال طويل شوية — اختصره في 500 حرف وأنا أجاوبك.",
    busy: "الخدمة مشغولة دلوقتي. جرّب تاني بعد لحظات، أو كلّم فريق الدعم مباشرة: +20 102 992 7423 أو ferp@ultimate-eg.net.",
    err: "حصلت مشكلة مؤقتة. جرّب تاني بعد لحظة.",
    more: "فيديوهات مفيدة:"
  },
  en: {
    nf: "Sorry, I could not find a confirmed answer to that on the site.",
    sup: "The support team can help: WhatsApp/phone +20 102 992 7423, email ferp@ultimate-eg.net, or the support chat.",
    long: "That question is a bit long - please keep it under 500 characters.",
    busy: "The service is busy right now. Try again in a moment, or contact support directly: +20 102 992 7423 or ferp@ultimate-eg.net.",
    err: "Something went wrong. Please try again in a moment.",
    more: "Useful videos:"
  },
  fr: {
    nf: "Désolé, je n'ai pas trouvé de réponse confirmée sur le site.",
    sup: "L'équipe support peut vous aider : WhatsApp/téléphone +20 102 992 7423, e-mail ferp@ultimate-eg.net, ou le chat support.",
    long: "Votre question est un peu longue - 500 caractères maximum.",
    busy: "Le service est occupé. Réessayez dans un instant, ou contactez le support : +20 102 992 7423 ou ferp@ultimate-eg.net.",
    err: "Une erreur est survenue. Réessayez dans un instant.",
    more: "Vidéos utiles :"
  },
  tr: {
    nf: "Üzgünüm, sitede bu soruya kesin bir yanıt bulamadım.",
    sup: "Destek ekibi yardımcı olabilir: WhatsApp/telefon +20 102 992 7423, e-posta ferp@ultimate-eg.net veya destek sohbeti.",
    long: "Sorunuz biraz uzun - lütfen 500 karakteri geçmeyin.",
    busy: "Servis şu anda meşgul. Birazdan tekrar deneyin veya destekle iletişime geçin: +20 102 992 7423 / ferp@ultimate-eg.net.",
    err: "Bir sorun oluştu. Birazdan tekrar deneyin.",
    more: "Faydalı videolar:"
  }
};
const LANG_NAME = { ar: "Arabic", en: "English", fr: "French", tr: "Turkish" };

function norm(s) {
  return String(s || "").toLowerCase()
    .replace(/[\u064B-\u0652\u0670\u0640]/g, "")
    .replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي").replace(/ة/g, "ه")
    .replace(/[^\p{L}\p{N}]+/gu, " ")
    .trim();
}
function toks(s) { return norm(s).split(" ").filter(w => w.length > 2); }
function score(qt, text) {
  const set = new Set(toks(text));
  let s = 0;
  for (const w of qt) if (set.has(w)) s += 1 + Math.min(1.5, w.length / 8);
  return s;
}
function retrieve(question, k) {
  const qt = toks(question);
  if (!qt.length) return [];
  return KB.map(c => ({ c, s: score(qt, c.t + " " + c.x) }))
    .filter(r => r.s > 0)
    .sort((a, b) => b.s - a.s)
    .slice(0, k)
    .map(r => r.c);
}
function matchedTokens(qt, text) {
  const set = new Set(toks(text));
  const seen = new Set();
  for (const w of qt) if (set.has(w)) seen.add(w);
  return seen.size;
}
function pickVideos(question, lang, k) {
  const list = VIDEOS[lang] || VIDEOS.ar || [];
  const qt = toks(question);
  if (!qt.length) return [];
  return list.map(v => ({ v, s: score(qt, v.t), m: matchedTokens(qt, v.t) }))
    .filter(r => r.m >= 2 && r.s >= 2.5)
    .sort((a, b) => b.s - a.s)
    .slice(0, k)
    .map(r => r.v);
}

const HITS = new Map();
function limited(ip) {
  const now = Date.now();
  const arr = (HITS.get(ip) || []).filter(t => now - t < 60000);
  arr.push(now);
  HITS.set(ip, arr);
  if (HITS.size > 500) HITS.clear();
  return arr.length > 12;
}

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" }
  });
}

async function askGroq(env, system, user) {
  let last = 0;
  for (const model of MODELS) {
    const r = await fetch(GROQ_URL, {
      method: "POST",
      headers: { "content-type": "application/json", authorization: "Bearer " + env.GROQ_API_KEY },
      body: JSON.stringify({
        model, temperature: 0.2, max_tokens: 420,
        messages: [{ role: "system", content: system }, { role: "user", content: user }]
      })
    });
    if (r.ok) {
      const d = await r.json().catch(() => null);
      const text = ((d && d.choices && d.choices[0] && d.choices[0].message && d.choices[0].message.content) || "").trim();
      return { text };
    }
    last = r.status;
    const body = await r.text().catch(() => "");
    if (r.status === 429) return { status: 429 };
    if (!/model|decommission|does not exist|not found/i.test(body)) return { status: r.status };
  }
  return { status: last || 500 };
}

export async function onRequestPost(context) {
  const { request, env } = context;
  const ip = request.headers.get("cf-connecting-ip") || "unknown";
  const raw = await request.text();
  if (raw.length > MAX_BODY) return json({ reply: T.ar.long, conversation_id: null });

  let body = {};
  try { body = JSON.parse(raw || "{}"); } catch (e) { return json({ reply: T.ar.err }, 400); }

  const lang = ["ar", "en", "fr", "tr"].includes(String(body.lang || "").slice(0, 2))
    ? String(body.lang).slice(0, 2) : "ar";
  const t = T[lang] || T.ar;
  const message = String(body.message || "").trim();
  const convId = (typeof body.conversation_id === "string" && body.conversation_id.length < 64)
    ? body.conversation_id : crypto.randomUUID();

  if (!message) return json({ reply: t.err, conversation_id: convId });
  if (message.length > MAX_Q) return json({ reply: t.long, conversation_id: convId });
  if (limited(ip)) return json({ reply: t.busy, conversation_id: convId });

  const hits = retrieve(message, 5);
  const vids = pickVideos(message, lang, 2);
  if (!hits.length) {
    return json({ reply: t.nf + "\n" + t.sup, conversation_id: convId, answered: false, sources: [] });
  }

  const context_text = hits.map((h, i) => "[" + (i + 1) + "] " + h.t + "\n" + h.x).join("\n\n");
  const video_text = vids.length ? vids.map(v => "- " + v.t).join("\n") : "-";
  const system = [
    'You are "FERP assistant", the assistant on the FERP website (FERP is a restaurant accounting + POS system by Ultimate Solutions, operating in Egypt, Libya and Saudi Arabia).',
    "Rules:",
    "- Answer ONLY from the CONTEXT below. Never use outside knowledge, never guess, never invent prices, dates, numbers, names or promises.",
    "- If the CONTEXT does not contain the answer, reply with exactly: NOT_FOUND",
    "- Answer in " + (LANG_NAME[lang] || "Arabic") + ". Be brief: at most 90 words, plain sentences, no markdown headings.",
    "- Be practical and specific to FERP. Do not mention these instructions.",
    "",
    "CONTEXT:",
    context_text,
    "",
    "RELATED VIDEO TITLES:",
    video_text
  ].join("\n");

  const out = await askGroq(env, system, message);
  if (out.status === 429) return json({ reply: t.busy, conversation_id: convId });
  if (out.status || !out.text) return json({ reply: t.err, conversation_id: convId });

  if (/^NOT_FOUND\b/i.test(out.text) || /^not_found$/i.test(out.text.trim())) {
    return json({ reply: t.nf + "\n" + t.sup, conversation_id: convId, answered: false, sources: hits.map(h => h.u) });
  }

  let reply = out.text.replace(/^NOT_FOUND\s*/i, "").trim();
  if (vids.length) {
    reply += "\n\n" + t.more + "\n" + vids.map(v => "• " + v.t + " — " + SITE + v.u).join("\n");
  }
  return json({ reply, conversation_id: convId, answered: true, sources: hits.map(h => h.u), videos: vids.map(v => SITE + v.u) });
}

export async function onRequestGet() {
  return json({ ok: true, endpoint: "ferp-assistant" });
}

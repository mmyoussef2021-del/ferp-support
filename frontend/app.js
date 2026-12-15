(() => {
  "use strict";

  const API = "";
  // شات الدعم البشري (tawk.to) — اتفحص إنه بيفتح شات فعلاً
  const TAWK_URL = "https://tawk.to/chat/6061c9a5067c2605c0bd4bcf/1f1uvncno";
  const state = {
    conversationId: null,
    lastQuestion: "",
    busy: false,
    support: { whatsapp: "https://wa.me/201029927423", phone: "+201029927423", email: "" },
  };

  const el = {
    chat: document.getElementById("chat"),
    messages: document.getElementById("messages"),
    welcome: document.getElementById("welcome"),
    chips: document.getElementById("chips"),
    form: document.getElementById("composer"),
    input: document.getElementById("input"),
    send: document.getElementById("send"),
    status: document.getElementById("status"),
    statusText: document.getElementById("statusText"),
    backdrop: document.getElementById("sheetBackdrop"),
    sheetClose: document.getElementById("sheetClose"),
    waLink: document.getElementById("waLink"),
    sheetAlt: document.getElementById("sheetAlt"),
    supportForm: document.getElementById("supportForm"),
    sheetDone: document.getElementById("sheetDone"),
  };

  const DOC_ICON =
    '<svg viewBox="0 0 24 24" width="13" height="13" aria-hidden="true"><path fill="currentColor" d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8Zm0 2.4L17.6 9H14Z"/></svg>';

  const BOT_AVATAR =
    '<span class="avatar" aria-hidden="true"><svg viewBox="0 0 48 48" width="22" height="22">' +
    '<rect width="48" height="48" rx="13" fill="#F38121"/><g fill="#fff">' +
    '<circle cx="15" cy="14" r="3.3"/><circle cx="24" cy="14" r="3.3"/><circle cx="33" cy="14" r="3.3"/>' +
    '<circle cx="15" cy="24" r="3.3"/><circle cx="24" cy="24" r="3.3"/><circle cx="15" cy="34" r="3.3"/>' +
    "</g></svg></span>";

  function scrollToBottom() {
    requestAnimationFrame(() => {
      el.chat.scrollTop = el.chat.scrollHeight;
    });
  }

  function hideWelcome() {
    if (el.welcome) el.welcome.style.display = "none";
  }

  function escapeHtml(text) {
    return String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  // اللينكات اللي بتيجي في الرد (زي لينكات فيديوهات الموقع) تتفتح على طول
  function linkify(html) {
    return String(html)
      .replace(/(https?:\/\/[^\s<]+)/g, function (url) {
        return '<a href="' + url + '" target="_blank" rel="noopener">' + url.replace(/^https?:\/\//, "").slice(0, 60) + "</a>";
      })
      .replace(/([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})/g, function (e) {
        return '<a href="mailto:' + e + '">' + e + "</a>";
      });
  }

  // شيل سطر «المصدر: ...» من نص الإجابة، لأن المصادر بتظهر كشرائح تحت الفقاعة
  function stripSourceLine(text) {
    // شيل سطر «المصدر: ...» من أي مكان في الرد (المصادر بتفضل في الـAPI واللوج)
    return String(text)
      .split("\n")
      .filter((line) => !/^\s*(المصدر|Source)\s*:/i.test(line))
      .join("\n")
      .trim();
  }

  function renderSources(sources) {
    if (!sources || !sources.length) return "";
    const chips = sources
      .slice(0, 3)
      .map((s) => {
        const label = s.label || s.title || "";
        return (
          '<span class="source-chip" title="' + escapeHtml((s.snippet || "").slice(0, 200)) + '">' +
          DOC_ICON + '<span class="src-label">' + escapeHtml(label) + "</span></span>"
        );
      })
      .join("");
    return '<div class="sources">' + chips + "</div>";
  }

  function addUserMessage(text) {
    hideWelcome();
    const node = document.createElement("div");
    node.className = "msg user";
    node.innerHTML = '<div class="bubble">' + escapeHtml(text) + "</div>";
    el.messages.appendChild(node);
    scrollToBottom();
  }

  function addTyping() {
    const node = document.createElement("div");
    node.className = "msg bot";
    node.dataset.typing = "1";
    node.innerHTML =
      BOT_AVATAR +
      '<div class="bubble"><span class="typing"><span></span><span></span><span></span></span></div>';
    el.messages.appendChild(node);
    scrollToBottom();
    return node;
  }

  // كلمات بتخلي العميل عايز حد من الفريق → نعرض الدعم على طول
  const SUPPORT_WORDS = /(دعم|الدعم|حد من الفريق|مع حد|فريق فيرب|مش عايز بوت)/;

  function addBotMessage(payload, forceSupport) {
    const showSupport = !!(payload.show_support || forceSupport);
    const body = stripSourceLine(payload.reply || "");
    const node = document.createElement("div");
    node.className = "msg bot";
    node.innerHTML =
      BOT_AVATAR +
      '<div class="bubble">' +
      linkify(escapeHtml(body)).replace(/\n/g, "<br>") +
      "" +  // شرائح المصادر اتشالت من الواجهة بقرار محمد (المصادر لسه في الـAPI واللوج)
      '<div class="msg-actions">' +
      '<button class="icon-btn" data-fb="up" data-mid="' + payload.message_id + '">مفيد</button>' +
      '<button class="icon-btn" data-fb="down" data-mid="' + payload.message_id + '">مش دقيق</button>' +
      "</div>" +
      (showSupport
        ? '<div class="support-row">' +
          '<button class="support-btn" type="button">كلّم الدعم' +
          '<svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true"><path d="M15 5l-7 7 7 7" stroke="currentColor" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>' +
          "</button>" +
          '<a class="support-btn support-live" href="' + TAWK_URL + '" target="_blank" rel="noopener">شات مباشر</a>' +
          "</div>"
        : "") +
      "</div>";

    const supportBtn = node.querySelector(".support-btn");
    if (supportBtn) supportBtn.addEventListener("click", () => openSheet(payload));
    node.querySelectorAll("[data-fb]").forEach((btn) => {
      btn.addEventListener("click", () => sendFeedback(btn, payload.message_id));
    });
    el.messages.appendChild(node);
    scrollToBottom();
  }

  function addErrorMessage() {
    const node = document.createElement("div");
    node.className = "msg bot";
    node.innerHTML =
      BOT_AVATAR +
      '<div class="bubble">حصلت مشكلة في الاتصال. جرّب تاني بعد لحظة، ولو استمرت كلّم الدعم.</div>';
    el.messages.appendChild(node);
    scrollToBottom();
  }

  async function sendFeedback(btn, messageId) {
    const value = btn.dataset.fb;
    btn.parentElement.querySelectorAll("[data-fb]").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    try {
      await fetch(API + "/api/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message_id: messageId, value }),
      });
    } catch (e) {
      /* التقييم مش حرج */
    }
  }

  async function ask(question) {
    if (state.busy) return;
    const text = (question || "").trim();
    if (!text) return;
    state.busy = true;
    state.lastQuestion = text;
    el.send.disabled = true;
    addUserMessage(text);
    el.input.value = "";
    const typing = addTyping();

    try {
      const res = await fetch(API + "/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: text, conversation_id: state.conversationId }),
      });
      typing.remove();
      if (!res.ok) throw new Error("http " + res.status);
      const data = await res.json();
      state.conversationId = data.conversation_id;
      addBotMessage(data, SUPPORT_WORDS.test(text));
      if (data.sources && data.sources.length) {
        /* مصدر أول إجابة ممكن نستخدمه لاحقًا */
      }
    } catch (e) {
      typing.remove();
      addErrorMessage();
    } finally {
      state.busy = false;
      el.send.disabled = false;
      el.input.focus();
    }
  }

  function openSheet(payload) {
    el.backdrop.hidden = false;
    el.sheetDone.hidden = true;
    el.waLink.href = state.support.whatsapp;
    const alt = [];
    if (state.support.phone) alt.push('<a href="tel:' + state.support.phone + '">' + state.support.phone + "</a>");
    if (state.support.email) alt.push('<a href="mailto:' + state.support.email + '">' + state.support.email + "</a>");
    el.sheetAlt.innerHTML = alt.length ? "أو: " + alt.join(" · ") : "";
  }

  function closeSheet() {
    el.backdrop.hidden = true;
  }

  el.form.addEventListener("submit", (e) => {
    e.preventDefault();
    ask(el.input.value);
  });

  el.chips.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => ask(chip.dataset.q));
  });

  el.sheetClose.addEventListener("click", closeSheet);
  el.backdrop.addEventListener("click", (e) => {
    if (e.target === el.backdrop) closeSheet();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeSheet();
  });

  el.supportForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const payload = {
      conversation_id: state.conversationId,
      name: document.getElementById("supName").value.trim(),
      phone: document.getElementById("supPhone").value.trim(),
      note: document.getElementById("supNote").value.trim(),
      question: state.lastQuestion,
    };
    try {
      const res = await fetch(API + "/api/support-request", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await res.json();
      if (data.whatsapp) state.support.whatsapp = data.whatsapp;
      if (data.phone) state.support.phone = data.phone;
      if (data.email) state.support.email = data.email;
      el.waLink.href = state.support.whatsapp;
      el.sheetDone.hidden = false;
    } catch (err) {
      el.sheetDone.hidden = false;
    }
  });

  async function health() {
    try {
      const res = await fetch(API + "/api/health");
      const data = await res.json();
      if (data.llm_provider) {
        el.statusText.textContent = "متصل";
      }
      el.status.classList.remove("offline");
    } catch (e) {
      el.status.classList.add("offline");
      el.statusText.textContent = "بيحاول يتصل…";
    }
  }

  health();
  el.input.focus();
})();

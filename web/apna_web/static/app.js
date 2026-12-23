import { TAGS, note, reason, setLang, t } from "./text.js";

const $ = (id) => document.getElementById(id);
const TABS = ["link", "ai", "docs", "set"];

// The private link carries both keys after '#'. Keep them for this tab only.
if (location.hash.length > 1) {
  sessionStorage.setItem("apna", location.hash.slice(1));
  history.replaceState(null, "", location.pathname);
}
const [appToken = "", approvalToken = ""] = (sessionStorage.getItem("apna") || "").split(".");

let status = null;
let docs = [];
let lastResult = null;
let history_ = [];
let running = null;

// Always build text with textContent, so nothing from a link or a model can run as code.
function el(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props);
  node.append(...children.filter((c) => c !== null));
  return node;
}

async function api(path, { method = "GET", body, approval = false, signal } = {}) {
  const headers = { "X-Apna-Token": appToken };
  if (body) headers["Content-Type"] = "application/json";
  if (approval) headers["X-Apna-Approval"] = approvalToken;
  try {
    return await fetch(path, { method, headers, body: body && JSON.stringify(body), signal });
  } catch (err) {
    if (err.name === "AbortError") throw err;
    throw new Error(t("failed"));
  }
}

async function data(path, options) {
  const res = await api(path, options);
  if (res.status === 401) throw new Error(t("noKey"));
  const body = res.status === 204 ? null : await res.json();
  if (!res.ok) throw new Error(typeof body?.detail === "string" ? body.detail : `Error ${res.status}`);
  return body;
}

function problem(message) {
  $("problem").textContent = message || "";
  $("problem").hidden = !message;
}

// Run an action for a button and show any failure.
async function run(action) {
  problem("");
  try { await action(); } catch (err) { problem(err.message); }
}

/* Tabs */
function show(name, focus = false) {
  for (const id of TABS) {
    const on = id === name;
    $(id).hidden = !on;
    $(`tab-${id}`).setAttribute("aria-selected", on);
    $(`tab-${id}`).tabIndex = on ? 0 : -1;
    if (on && focus) $(`tab-${id}`).focus();
  }
}
TABS.forEach((id, i) => {
  $(`tab-${id}`).onclick = () => show(id);
  $(`tab-${id}`).onkeydown = (e) => {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[e.key];
    if (step) show(TABS[(i + step + TABS.length) % TABS.length], true);
  };
});

/* Link Inspector */
function drawResult() {
  if (!lastResult) return $("result").replaceChildren();
  const { report: r, svg, wantedQr } = lastResult;
  const card = el("div", { className: `card ${r.verdict}` }, el("p", { className: "verdict", textContent: t(r.verdict) }));
  if (r.domain) card.append(el("p", {}, `${t("site")}: `, el("span", { className: "site", textContent: r.domain })));
  if (r.reasons.length) card.append(el("ul", {}, ...r.reasons.map((x) => el("li", { textContent: reason(x) }))));
  if (r.redirects.length > 1) {
    card.append(el("p", { textContent: `${t("path")}:` }),
      el("ol", {}, ...r.redirects.map((h) => el("li", { className: "site", textContent: `${h.url} (${h.status})` }))));
  }
  if (r.verdict === "no_known_issues") card.append(el("p", { textContent: t("notSafe") }));
  for (const n of r.notes) card.append(el("span", { className: "meta", textContent: note(n) }));
  if (svg) {
    const src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
    card.append(el("img", { className: "qr", src, alt: t("qrAlt") }),
      el("button", { type: "button", textContent: t("download"), onclick: () => el("a", { href: src, download: "apna-qr.svg" }).click() }));
  } else if (wantedQr) card.append(el("p", { textContent: t("qrRefused") }));
  $("result").replaceChildren(card);
}
$("link-form").onsubmit = (e) => {
  e.preventDefault();
  run(async () => {
    const button = e.submitter;
    if (button) button.disabled = true;
    try {
      const body = { url: $("url").value, online: $("online").checked };
      lastResult = { report: await data("/v1/links/inspect", { method: "POST", body }) };
      drawResult();
    } finally { if (button) button.disabled = false; }
  });
};
$("qr").onclick = () => run(async () => {
  if (!$("link-form").reportValidity()) return;
  const out = await data("/v1/links/qr", { method: "POST", body: { url: $("url").value } });
  lastResult = { ...out, wantedQr: true };
  drawResult();
});

/* Approval */
function askApproval(p) {
  $("ap-where").textContent = `${t("apWhere")} ${p.provider} (${p.url}), ${p.model}`;
  const hidden = Object.entries(p.hidden).map(([k, n]) => `${k} × ${n}`).join(", ");
  $("ap-hidden").textContent = hidden ? `${t("apHidden")} ${hidden}` : "";
  $("ap-body").textContent = p.messages.map((m) => `${m.role}:\n${m.content}`).join("\n\n");
  $("approval").returnValue = "no";
  $("approval").showModal();
  return new Promise((done) => {
    $("approval").onclose = () => done($("approval").returnValue === "yes");
  });
}
$("ap-yes").onclick = () => $("approval").close("yes");
$("ap-no").onclick = () => $("approval").close("no");

/* Chat */
async function* events(res) {
  const reader = res.body.pipeThrough(new TextDecoderStream()).getReader();
  let buffer = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) return;
    buffer += value;
    const parts = buffer.split("\n\n");
    buffer = parts.pop();
    for (const part of parts) {
      const [first, second] = part.split("\n");
      yield { event: first.slice(7), data: JSON.parse(second.slice(6)) };
    }
  }
}

async function chat(signal) {
  const body = { messages: history_, use_documents: $("use-docs").checked, prefer_cloud: $("cloud").checked };
  let res = await api("/v1/chat", { method: "POST", body, signal });
  if (res.status === 409) {
    const p = await res.json();
    const yes = await askApproval(p);
    await data(`/v1/approvals/${p.id}`, { method: "POST", body: { approve: yes }, approval: true });
    if (!yes) throw new Error(t("denied"));
    res = await api("/v1/chat", { method: "POST", body: { ...body, approval_id: p.id }, signal });
  }
  if (!res.ok) {
    const detail = (await res.json()).detail;
    throw new Error(res.status === 401 ? t("noKey") : res.status === 503 ? t("notReady") : typeof detail === "string" ? detail : `Error ${res.status}`);
  }
  return res;
}

$("chat-form").onsubmit = async (e) => {
  e.preventDefault();
  const question = $("ask").value.trim();
  if (!question || running) return;
  problem("");
  running = new AbortController();
  $("send").disabled = $("clear").disabled = true;
  $("stop").hidden = false;
  history_.push({ role: "user", content: question });
  $("chat").append(el("div", { className: "msg me", textContent: question }));
  $("ask").value = "";
  let bubble = null, answer = "", failure = "";
  try {
    const res = await chat(running.signal);
    const words = el("span", { textContent: t("thinking") });
    bubble = el("div", { className: "msg" }, words);
    $("chat").append(bubble);
    let finished = false;
    for await (const { event, data: d } of events(res)) {
      if (event === "text") { answer += d.text; words.textContent = answer; }
      if (event === "error") failure = d.message;
      if (event === "done") finished = true;
      if (event === "start") {
        const where = d.location === "local" ? t("local") : t("cloudWord");
        bubble.append(el("span", { className: "meta", textContent: `${d.backend} · ${d.model} · ${where}` }));
        if ($("use-docs").checked) {
          const list = d.sources.map((s, i) => `[${i + 1}] ${s.name}, ${t("line")} ${s.line}`).join("; ");
          bubble.append(el("span", { className: "meta", textContent: list ? `${t("sources")}: ${list}` : t("noDocs") }));
        }
      }
    }
    if (!finished && !failure) failure = t("failed");
  } catch (err) {
    failure = err.name === "AbortError" ? t("stopped") : err.message;
  }
  if (bubble && !answer) bubble.remove();
  if (failure) $("chat").append(el("div", { className: "msg err", textContent: failure }));
  if (answer) history_.push({ role: "assistant", content: answer });
  else { history_.pop(); $("ask").value = question; }
  running = null;
  $("send").disabled = $("clear").disabled = false;
  $("stop").hidden = true;
};
$("stop").onclick = () => running?.abort();
$("clear").onclick = () => { history_ = []; $("chat").replaceChildren(); };

/* Documents */
function drawDocs() {
  $("doc-list").replaceChildren(...(docs.length ? docs.map((d) => el("li", {},
    el("span", { textContent: d.private ? `${d.name} (${t("privateWord")})` : d.name }),
    el("button", {
      type: "button", textContent: t("remove"), ariaLabel: `${t("remove")}: ${d.name}`,
      onclick: () => run(async () => {
        await data(`/v1/documents?name=${encodeURIComponent(d.name)}`, { method: "DELETE" });
        await loadDocs();
      }),
    }))) : [el("li", { className: "muted", textContent: t("empty") })]));
}
async function loadDocs() { docs = await data("/v1/documents"); drawDocs(); }
$("file").onchange = () => run(async () => {
  const bad = [];
  for (const file of $("file").files) {
    let text = null;
    if (file.size <= 2_000_000) {
      try { text = new TextDecoder("utf-8", { fatal: true }).decode(await file.arrayBuffer()); } catch { /* not text */ }
    }
    if (!text || text.includes("\0")) { bad.push(file.name); continue; }
    await data("/v1/documents", { method: "POST", body: { name: file.name, text, private: $("private").checked } });
  }
  $("file").value = "";
  await loadDocs();
  if (bad.length) problem(`${t("badFile")} ${bad.join(", ")}`);
});

/* Settings */
function drawStatus() {
  if (!status) return;
  const ready = status.backends.find((b) => b.location === "local" && b.models?.length);
  $("ai-state").textContent = ready ? `${t("ready")} ${ready.id} (${ready.models[0]})` : t("notReady");
  const canCloud = status.mode === "ask" && status.backends.some((b) => b.location === "cloud");
  $("cloud-row").hidden = !canCloud;
  if (!canCloud) $("cloud").checked = false;
  for (const r of document.querySelectorAll("[name=mode]")) r.checked = r.value === status.mode;
  $("backends").replaceChildren(...status.backends.map((b) => el("li", {},
    el("span", { textContent: `${b.id} (${b.location === "local" ? t("local") : t("cloudWord")})` }),
    el("span", { className: "meta", textContent: b.location === "cloud" ? t("configured") : b.models?.length ? b.models.join(", ") : t("off") }))));
}
async function loadStatus() { status = await data("/v1/status"); drawStatus(); }
$("refresh").onclick = () => run(loadStatus);
for (const r of document.querySelectorAll("[name=mode]")) {
  r.onchange = () => run(async () => {
    try { await data("/v1/mode", { method: "PUT", body: { mode: r.value }, approval: true }); } finally { await loadStatus(); }
  });
}

/* Language */
function language(code) {
  setLang(code);
  document.documentElement.lang = TAGS[code];
  for (const node of document.querySelectorAll("[data-t]")) node.textContent = t(node.dataset.t);
  drawResult(); drawDocs(); drawStatus();
}
$("lang").onchange = () => { localStorage.setItem("apna-lang", $("lang").value); language($("lang").value); };
$("lang").value = localStorage.getItem("apna-lang") in TAGS ? localStorage.getItem("apna-lang") : "mix";
language($("lang").value);
show("link");
run(async () => {
  if (!appToken) throw new Error(t("noKey"));
  await loadStatus();
  await loadDocs();
});

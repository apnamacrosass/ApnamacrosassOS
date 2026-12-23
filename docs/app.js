import { calc } from "./calc.js";
import { inspect } from "./check.js";
import { TAGS, reason, setLang, t } from "./text.js";

// Text that only the website has. Order: Hinglish, Hindi, English.
const W = {
  welcome: ["Apna desktop, seedha browser mein", "अपना डेस्कटॉप, सीधे ब्राउज़र में", "Your Apna desktop, in the browser"],
  welcomeText: ["Neeche se koi app kholein. Kuch install nahi karna, account bhi nahi chahiye.", "नीचे से कोई ऐप खोलें। न इंस्टॉल करना है, न खाता चाहिए।", "Open an app below. Nothing to install and no account needed."],
  link: ["Link check", "लिंक जाँच", "Link check"], qr: ["QR code", "QR कोड", "QR code"], notes: ["Notes", "नोट्स", "Notes"],
  calc: ["Calculator", "कैलकुलेटर", "Calculator"], about: ["Jaankari", "जानकारी", "About"],
  close: ["Band karein", "बंद करें", "Close"], max: ["Bada ya chhota karein", "बड़ा या छोटा करें", "Resize"],
  example: ["Udaharan: ye ek naqli jaisa link hai. Apna link paste karke check karein.", "उदाहरण: यह एक नक़ली जैसा लिंक है। अपना लिंक पेस्ट करके जाँचें।", "Example: this link imitates a real site. Paste your own link to check it."],
  offline: ["Sirf link ka naam aur likhawat check hui. Website kholi nahi gayi.", "केवल लिंक का नाम और लिखावट जाँची गई। वेबसाइट खोली नहीं गई।", "Only the link's text was checked. The website was not opened."],
  invalid: ["Ye sahi web link nahi lagta. Poora link dobara paste karein.", "यह सही वेब लिंक नहीं लगता। पूरा लिंक दोबारा पेस्ट करें।", "This does not look like a web link. Paste the full link again."],
  qrTitle: ["Link ka QR code banayein", "लिंक का QR कोड बनाएँ", "Make a QR code for a link"],
  qrIntro: ["Shak wale link ka QR code nahi banta.", "संदिग्ध लिंक का QR कोड नहीं बनता।", "Suspicious links are refused."],
  qrSave: ["Save karne ke liye QR ko dabakar rakhein, ya right-click karein.", "सेव करने के लिए QR को दबाकर रखें, या राइट-क्लिक करें।", "To save it, press and hold the QR code, or right-click it."],
  qrLong: ["Link QR code ke liye bahut lamba hai.", "लिंक QR कोड के लिए बहुत लंबा है।", "The link is too long for a QR code."],
  noteNew: ["Naya note", "नया नोट", "New note"], noteLabel: ["Note ka text", "नोट का टेक्स्ट", "Note text"], noteEmpty: ["Khaali note", "ख़ाली नोट", "Empty note"],
  noteSaved: ["Isi browser mein save hai.", "इसी ब्राउज़र में सेव है।", "Saved in this browser only."],
  noteFail: ["Save nahi hua: browser ne jagah nahi di. Text copy kar lein.", "सेव नहीं हुआ: ब्राउज़र ने जगह नहीं दी। टेक्स्ट कॉपी कर लें।", "Not saved: the browser refused storage. Copy your text."],
  noteSure: ["Pakka hatayein?", "पक्का हटाएँ?", "Really remove?"],
  calcLabel: ["Hisaab likhein", "हिसाब लिखें", "Type a sum"], calcBad: ["Hisaab adhoora ya galat hai", "हिसाब अधूरा या ग़लत है", "The sum is incomplete or invalid"],
  aboutTitle: ["Apna web alpha", "अपना वेब अल्फ़ा", "Apna web alpha"],
  aboutWeb: ["Ye APNAMACROSASS OS ka chhota web version hai. Ye asli OS nahi hai, isme sirf kuch tools hain.", "यह APNAMACROSASS OS का छोटा वेब संस्करण है। यह असली OS नहीं है, इसमें केवल कुछ टूल हैं।", "This is a small web version of APNAMACROSASS OS. It is not the full system, only a few of its tools."],
  aboutOnlyOs: ["Ye sirf computer wale OS mein hai", "यह केवल कंप्यूटर वाले OS में है", "Only in the OS for computers"],
  os1: ["Apna AI, jo aapke computer par chalta hai", "अपना AI, जो आपके कंप्यूटर पर चलता है", "Apna AI, which runs on your own computer"],
  os2: ["Link ke redirect ki jaanch", "लिंक के रीडायरेक्ट की जाँच", "Following a link's redirects"],
  os3: ["Files, apps aur disk encryption", "फ़ाइलें, ऐप और डिस्क एन्क्रिप्शन", "Files, apps and disk encryption"],
  aboutPrivacy: ["Aapke links, notes aur hisaab isi browser mein rehte hain, hum unhe kahin nahi bhejte. Browser ka data saaf karne par notes mit jaate hain.", "आपके लिंक, नोट्स और हिसाब इसी ब्राउज़र में रहते हैं, हम उन्हें कहीं नहीं भेजते। ब्राउज़र का डेटा साफ़ करने पर नोट्स मिट जाते हैं।", "Your links, notes and sums stay in this browser and are not sent anywhere. Clearing the browser's data deletes your notes."],
  source: ["GitHub par code dekhein", "GitHub पर कोड देखें", "See the code on GitHub"],
};
const APPS = {
  link: '<path d="M10 14a4 4 0 0 0 6 0l3-3a4 4 0 0 0-6-6l-1 1M14 10a4 4 0 0 0-6 0l-3 3a4 4 0 0 0 6 6l1-1"/>',
  qr: '<path d="M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h2v2M20 14v2M14 20h2M20 20v0"/>',
  notes: '<path d="M6 3h9l4 4v14H6zM9 10h7M9 14h7M9 18h4"/>',
  calc: '<path d="M5 3h14v18H5zM8 7h8M8 12h0M12 12h0M16 12h0M8 17h0M12 17h0M16 17h0"/>',
  about: '<path d="M12 11v6M12 7v0"/><circle cx="12" cy="12" r="9"/>',
};
const $ = (id) => document.getElementById(id);
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
// The address is shared with other sites of the same owner, so every key has our prefix.
const store = {
  get(key) { try { return JSON.parse(localStorage.getItem("apna-os." + key)); } catch { return null; } },
  set(key, value) { try { localStorage.setItem("apna-os." + key, JSON.stringify(value)); return true; } catch { return false; } },
};
let lang = store.get("lang") in TAGS ? store.get("lang") : "mix";
const w = (key) => W[key][Object.keys(TAGS).indexOf(lang)];

// ---- windows: the address (#link, #qr…) names the front one, so the Back button works ----
let stack = [];
const win = (id) => $("app-" + id);
const go = (id) => { route(id); location.hash = id; };
const close = (id) => { stack = stack.filter((x) => x !== id); go(stack.at(-1) ?? "home"); };

function paint() {
  const front = stack.at(-1);
  for (const id of Object.keys(APPS)) {
    win(id).hidden = !stack.includes(id);
    win(id).style.zIndex = stack.indexOf(id) + 1;
    const button = $("dock-" + id);
    button.classList.toggle("open", stack.includes(id));
    button.classList.toggle("front", id === front);
    button.setAttribute("aria-current", id === front);
  }
}
function route(id) {
  stack = Object.hasOwn(APPS, id) ? [...stack.filter((x) => x !== id), id] : [];
  paint();
}
Object.keys(APPS).forEach((id, i) => {
  for (const [place, prefix] of [["grid", "icon-"], ["dock", "dock-"]]) {
    const b = el("button", { type: "button", className: "app", id: prefix + id, onclick: () => go(id) });
    b.innerHTML = `<svg viewBox="0 0 24 24" aria-hidden="true">${APPS[id]}</svg><span></span>`;
    $(place).append(b);
  }
  const box = win(id), body = el("div", { className: "body" }, ...box.childNodes);
  const bar = el("div", { className: "bar" }, el("span"),
    el("button", { type: "button", className: "big", textContent: "□", onclick: () => box.classList.toggle("max") }),
    el("button", { type: "button", className: "shut", textContent: "✕", onclick: () => close(id) }));
  box.append(bar, body);
  Object.assign(box.style, { right: `${24 + i * 12}px`, top: `${12 + i * 14}px` });
  box.addEventListener("pointerdown", (e) => { if (stack.at(-1) !== id && !e.target.closest(".bar button")) go(id); });
  bar.addEventListener("pointerdown", (e) => {
    if (e.target.closest("button") || box.classList.contains("max") || matchMedia("(max-width: 1059px)").matches) return;
    const x = e.clientX - box.offsetLeft, y = e.clientY - box.offsetTop, desk = $("desk");
    bar.setPointerCapture(e.pointerId);
    bar.onpointermove = (m) => {
      const left = Math.max(80 - box.offsetWidth, Math.min(desk.clientWidth - 120, m.clientX - x));
      Object.assign(box.style, { right: "auto", left: `${left}px`, top: `${Math.max(0, Math.min(desk.clientHeight - 44, m.clientY - y))}px` });
    };
    bar.onpointerup = bar.onpointercancel = () => { bar.onpointermove = null; };
  });
});
addEventListener("hashchange", () => route(location.hash.slice(1)));
addEventListener("keydown", (e) => { if (e.key === "Escape" && stack.length) close(stack.at(-1)); });

// ---- link check and QR code ----
const EXAMPLE = "https://g00gle.com/login";
let checked = EXAMPLE, qrFor = null;
function reportCard(r) {
  const card = el("div", { className: `card ${r.verdict}` }, el("p", { className: "verdict", textContent: t(r.verdict) }));
  if (r.error) card.append(el("p", { textContent: w("invalid") }));
  if (r.host) card.append(el("p", {}, `${t("site")}: `, el("span", { className: "site", textContent: r.host })));
  if (r.reasons.length) card.append(el("ul", {}, ...r.reasons.map((x) => el("li", { textContent: reason(x) }))));
  if (r.verdict === "no_known_issues") card.append(el("p", { textContent: t("notSafe") }));
  if (!r.error) card.append(el("p", { className: "muted", textContent: w("offline") }));
  return card;
}
function showLink() {
  if (checked === null) return;
  $("result").replaceChildren(...(checked === EXAMPLE ? [el("p", { className: "muted", textContent: w("example") })] : []), reportCard(inspect(checked)));
}
function showQr() {
  if (qrFor === null) return;
  const r = inspect(qrFor), out = $("qr-result");
  if (r.verdict !== "no_known_issues") return out.replaceChildren(el("p", { textContent: t("qrRefused") }), reportCard(r));
  if (r.url.length > 1000) return out.replaceChildren(el("p", { textContent: w("qrLong") }));
  const code = window.qrcode(0, "M");
  code.addData(r.url);
  code.make();
  out.replaceChildren(el("div", { className: "card" }, el("img", { className: "qr", src: code.createDataURL(8, 32), alt: t("qrAlt") }),
    el("p", { className: "site", textContent: r.url }), el("p", { className: "muted", textContent: w("qrSave") })));
}
$("url").value = EXAMPLE;
$("link-form").addEventListener("submit", (e) => { e.preventDefault(); checked = $("url").value; showLink(); });
$("to-qr").addEventListener("click", () => { $("qr-url").value = qrFor = $("url").value; showQr(); go("qr"); });
$("qr-form").addEventListener("submit", (e) => { e.preventDefault(); qrFor = $("qr-url").value; showQr(); });

// ---- notes ----
const saved = store.get("notes");
let notes = Array.isArray(saved) ? saved.filter((n) => typeof n === "string") : [], current = 0, sure = false;
if (!notes.length) notes = [""];
function drawNotes() {
  $("note-list").replaceChildren(...notes.map((n, i) => {
    const b = el("button", { type: "button", textContent: n.trim().split("\n")[0].slice(0, 40) || w("noteEmpty"), onclick: () => { current = i; openNote(); } });
    b.setAttribute("aria-pressed", i === current);
    return b;
  }));
  $("note-del").textContent = sure ? w("noteSure") : t("remove");
}
function openNote() { sure = false; $("note-text").value = notes[current]; drawNotes(); }
function saveNotes() { $("note-state").textContent = w(store.set("notes", notes) ? "noteSaved" : "noteFail"); }
$("note-text").addEventListener("input", (e) => { notes[current] = e.target.value; sure = false; saveNotes(); drawNotes(); });
$("note-new").addEventListener("click", () => {
  const blank = notes.findIndex((n) => !n.trim());
  current = blank >= 0 ? blank : notes.push("") - 1;
  openNote();
  $("note-text").focus();
});
$("note-del").addEventListener("click", () => {
  if (notes[current].trim() && !sure) { sure = true; return drawNotes(); }
  notes.splice(current, 1);
  if (!notes.length) notes = [""];
  current = Math.min(current, notes.length - 1);
  saveNotes();
  openNote();
});
// Another tab changed the notes: show its version instead of overwriting it later.
addEventListener("storage", (e) => {
  if (e.key !== "apna-os.notes") return;
  const other = store.get("notes");
  if (Array.isArray(other) && other.length) { notes = other; current = Math.min(current, notes.length - 1); openNote(); }
});

// ---- calculator ----
let calcFailed = false;
function solve(final) {
  const text = $("calc-in").value;
  calcFailed = false;
  try { $("calc-out").textContent = text.trim() ? "= " + calc(text) : ""; } catch { calcFailed = final; $("calc-out").textContent = final ? w("calcBad") : ""; }
  $("calc-out").classList.toggle("bad", calcFailed);
}
for (const key of ["C", "(", ")", "÷", "7", "8", "9", "×", "4", "5", "6", "−", "1", "2", "3", "+", "0", ".", "⌫", "="]) {
  $("keys").append(el("button", { type: "button", textContent: key, onclick() {
    const input = $("calc-in");
    if (key === "=") return solve(true);
    input.value = key === "C" ? "" : key === "⌫" ? input.value.slice(0, -1) : input.value + key;
    solve(false);
  } }));
}
$("calc-in").addEventListener("input", () => solve(false));
$("calc-in").addEventListener("keydown", (e) => { if (e.key === "Enter") solve(true); });

// ---- language and clock ----
function translate() {
  setLang(lang);
  document.documentElement.lang = TAGS[lang];
  $("lang").value = lang;
  for (const n of document.querySelectorAll("[data-t]")) n.textContent = t(n.dataset.t);
  for (const n of document.querySelectorAll("[data-w]")) n.textContent = w(n.dataset.w);
  for (const id of Object.keys(APPS)) {
    for (const n of [$("icon-" + id), $("dock-" + id), win(id).querySelector(".bar")]) n.querySelector("span").textContent = w(id);
    $("dock-" + id).setAttribute("aria-label", w(id));
    win(id).setAttribute("aria-label", w(id));
    win(id).querySelector(".big").setAttribute("aria-label", w("max"));
    win(id).querySelector(".shut").setAttribute("aria-label", w("close"));
  }
  showLink(); showQr(); openNote(); tick();
  $("note-state").textContent = w("noteSaved");
  if (calcFailed) solve(true);
}
function tick() { $("clock").textContent = new Date().toLocaleTimeString(lang === "hi" ? "hi-IN" : "en-IN", { hour: "numeric", minute: "2-digit" }); }
$("lang").addEventListener("change", (e) => { lang = e.target.value; store.set("lang", lang); translate(); });
setInterval(tick, 5000);
translate();
// A wide screen starts with the link check open; a phone starts at the home screen.
if (!location.hash && matchMedia("(min-width: 1060px)").matches) { stack = ["link"]; paint(); } else route(location.hash.slice(1));

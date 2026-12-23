// The offline link check of cybersecurity/link-inspector, for the browser. No network, no storage.
import { BAIT, BRANDS, CONFUSABLE, SHORTENERS, SUFFIX2 } from "./rules.js";

const SCRIPTS = ["Latin", "Cyrillic", "Greek", "Devanagari", "Bengali", "Gurmukhi", "Gujarati", "Oriya", "Tamil",
  "Telugu", "Kannada", "Malayalam", "Arabic", "Hebrew", "Thai", "Armenian", "Georgian", "Cherokee", "Han", "Hiragana",
  "Katakana", "Hangul"].map((s) => [s, new RegExp(`\\p{Script=${s}}`, "u")]);

class InvalidUrl extends Error {}

export function registrableDomain(host) {
  const labels = host.split(".");
  if (labels.length <= 2) return host;
  return labels.slice(SUFFIX2.includes(labels.slice(-2).join(".")) ? -3 : -2).join(".");
}

// RFC 3492 decoding of one "xn--" label.
function fromPunycode(label) {
  if (!label.startsWith("xn--")) return label;
  const input = label.slice(4), cut = input.lastIndexOf("-");
  const out = cut > 0 ? [...input.slice(0, cut)] : [];
  let n = 128, i = 0, bias = 72;
  for (let at = cut > 0 ? cut + 1 : 0; at < input.length;) {
    const start = i;
    for (let w = 1, k = 36; ; k += 36) {
      const c = input.charCodeAt(at++), digit = c >= 97 ? c - 97 : c - 22;
      if (!(digit >= 0 && digit < 36)) throw new InvalidUrl("the website name is not valid");
      i += digit * w;
      const t = Math.min(26, Math.max(1, k - bias));
      if (digit < t) break;
      w *= 36 - t;
    }
    const size = out.length + 1;
    let delta = Math.floor((i - start) / (start === 0 ? 700 : 2)), k = 0;
    for (delta += Math.floor(delta / size); delta > 455; k += 36) delta = Math.floor(delta / 35);
    bias = k + Math.floor((36 * delta) / (delta + 38));
    n += Math.floor(i / size);
    i %= size;
    out.splice(i++, 0, String.fromCodePoint(n));
  }
  return out.join("");
}

export function parse(raw) {
  let text = raw.trim();
  if (!text || text.length > 4096) throw new InvalidUrl("the link is empty or too long");
  if (/[\p{Cc}\p{Cf}\p{Zs}\p{Zl}\p{Zp}]/u.test(text)) throw new InvalidUrl("the link contains spaces or hidden characters");
  // Browsers treat "\" as "/" in web links; do the same so both see the same host.
  text = text.replace(/^[^?]*/, (head) => head.replaceAll("\\", "/"));
  if (!/^[a-z][a-z0-9+.-]*:/i.test(text) || /^[^/?#:]+\.[^/?#:]+:\d+(?:[/?#]|$)/.test(text)) {
    text = "https://" + text.replace(/^\/+/, "");
  }
  const scheme = text.match(/^[^:]*/)[0].toLowerCase();
  if (scheme !== "http" && scheme !== "https") throw new InvalidUrl(`'${scheme}:' links are not web pages`);
  const authority = text.slice(scheme.length + 1).match(/^\/\/([^/?#]*)/)?.[1] ?? "";
  const written = authority.slice(authority.lastIndexOf("@") + 1).replace(/:\d*$/, "");
  if (!written) throw new InvalidUrl("the link has no website name");
  let u;
  try { u = new URL(text); } catch { throw new InvalidUrl("the link is not valid"); }
  const v6 = u.hostname.startsWith("[");
  const host = v6 ? u.hostname.slice(1, -1) : u.hostname.replace(/\.+$/, "");
  const ip = v6 || /^\d+\.\d+\.\d+\.\d+$/.test(host) ? host : null;
  if (!ip && (written.includes("%") || !/^[a-z0-9_-]+(\.[a-z0-9_-]+)*$/.test(host))) {
    throw new InvalidUrl("the website name is not valid");
  }
  u.username = u.password = u.hash = "";
  return {
    url: u.href, scheme, host, path: u.pathname, ip,
    displayHost: ip ?? host.split(".").map(fromPunycode).join("."),
    port: Number(u.port) || (scheme === "https" ? 443 : 80),
    hasUserinfo: authority.includes("@"),
    ipObscured: Boolean(ip) && !v6 && written.normalize("NFKC").toLowerCase().replace(/\.+$/, "") !== ip,
    domain: ip ?? registrableDomain(host),
  };
}

const skeleton = (text) => [...text.normalize("NFKD").replace(/\p{M}/gu, "")].map((c) => CONFUSABLE[c] ?? c).join("")
  .replaceAll("rn", "m").replaceAll("vv", "w");

function oneEdit(a, b) {
  if (a === b || Math.abs(a.length - b.length) > 1) return false;
  let i = 0;
  while (i < Math.min(a.length, b.length) && a[i] === b[i]) i++;
  if (a.length === b.length) {
    return a.slice(i + 1) === b.slice(i + 1) || a.slice(i + 1, i + 2) + a[i] + a.slice(i + 2) === b.slice(i);
  }
  const [long, short] = a.length > b.length ? [a, b] : [b, a];
  return long.slice(i + 1) === short.slice(i);
}

function brandSignal(p) {
  if (p.ip || Object.values(BRANDS).some((sites) => sites.includes(p.domain))) return null;
  const shown = registrableDomain(p.displayHost), main = shown.split(".")[0];
  const parts = main.split("-").filter(Boolean), words = [main, ...parts];
  const sub = p.displayHost.slice(0, -shown.length).split(/[.-]/);
  for (const brand of Object.keys(BRANDS)) {
    if (words.some((w) => w !== brand && skeleton(w) === skeleton(brand))) {
      return ["lookalike", 60, `The name imitates '${brand}' with look-alike letters.`];
    }
    if (brand.length >= 6 && words.some((w) => oneEdit(w, brand))) {
      return ["lookalike", 45, `The name is one letter away from '${brand}'.`];
    }
    if (sub.includes(brand)) return ["brand_in_subdomain", 45, `It mentions '${brand}', but the real site is '${p.domain}'.`];
    if (parts.includes(brand)) return ["brand_in_domain", 30, `It uses the name '${brand}' but is not a known official site.`];
  }
  return null;
}

const mixesScripts = (label) => new Set([...label].filter((c) => /\p{L}/u.test(c))
  .map((c) => SCRIPTS.find(([, re]) => re.test(c))?.[0] ?? "?")).size > 1;

function signals(p) {
  const dots = (s) => s.split(".").length;
  const bait = [...new Set(`${p.host}${p.path}`.toLowerCase().split(/[^a-z0-9]+/))].filter((w) => BAIT.includes(w)).sort();
  return [
    p.hasUserinfo && ["userinfo", 40, "Text before '@' hides the real website name."],
    p.ip && ["ip_host", 30, "It uses a number address instead of a website name."],
    p.ipObscured && ["ip_obscured", 30, "The number address is written in a disguised form."],
    p.host !== p.displayHost && ["punycode", 10, "The name uses international letters. Read it carefully."],
    p.displayHost.split(".").some(mixesScripts) && ["mixed_script", 40, "One word mixes letters from different alphabets."],
    brandSignal(p),
    p.scheme === "http" && ["no_https", 10, "The connection is not encrypted (http)."],
    p.port !== 80 && p.port !== 443 && ["odd_port", 10, `It uses an unusual port (${p.port}).`],
    SHORTENERS.includes(p.domain) && ["shortener", 10, "It is a short link, so the real destination is hidden."],
    !p.ip && dots(p.host) - dots(p.domain) >= 3 && ["deep_subdomain", 15, "It has an unusually long chain of sub-names."],
    !p.ip && p.host.replaceAll("xn--", "").split("-").length > 3 && ["many_hyphens", 10, "The name has many hyphens."],
    bait.length && ["bait_words", 10, `It uses words common in scams: ${bait.join(", ")}.`],
    /\.(apk|exe|msi|scr|bat|cmd|js|vbs|jar|ps1|dmg|iso)$/i.test(p.path) && ["risky_file", 20, "It downloads a program or script file."],
  ].filter(Boolean).map(([code, points, message]) => ({ code, points, message }));
}

export function inspect(raw) {
  let p;
  try { p = parse(raw); } catch (e) {
    if (!(e instanceof InvalidUrl)) throw e;
    return { verdict: "could_not_check", score: 0, reasons: [], error: e.message };
  }
  const reasons = signals(p).sort((a, b) => b.points - a.points);
  const score = Math.min(100, reasons.reduce((sum, r) => sum + r.points, 0));
  return { verdict: score >= 40 ? "suspicious" : "no_known_issues", score, reasons, url: p.url, host: p.displayHost, domain: p.domain };
}

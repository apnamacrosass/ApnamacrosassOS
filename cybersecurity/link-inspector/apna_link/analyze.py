"""Offline URL analysis. Pure functions: no network and no storage."""

import ipaddress
import re
import socket
import unicodedata
from dataclasses import dataclass
from urllib.parse import urlsplit, urlunsplit

MAX_URL = 4096


class InvalidUrl(ValueError):
    pass


@dataclass(frozen=True)
class Signal:
    code: str
    points: int
    message: str


@dataclass(frozen=True)
class ParsedUrl:
    url: str
    scheme: str
    host: str  # ASCII (punycode) form
    display_host: str  # Unicode form
    port: int
    has_userinfo: bool
    ip: str | None
    ip_obscured: bool
    domain: str  # registrable domain, best effort


# Common multi-part suffixes only. The full Public Suffix List is future work.
_SUFFIX2 = {
    f"{a}.{b}"
    for b, parts in {
        "in": "co net org gov nic ac edu res gen firm ind bank fin",
        "uk": "co org gov ac net ltd plc",
        "au": "com net org gov edu",
        "nz": "co net org govt ac",
        "jp": "co ne or go ac",
        "br": "com net org gov",
        "za": "co org gov",
        "sg": "com org gov edu",
        "bd": "com org gov edu",
        "np": "com org gov edu",
        "pk": "com org gov edu",
        "cn": "com net org gov",
    }.items()
    for a in parts.split()
} | {
    "github.io", "gitlab.io", "vercel.app", "netlify.app", "pages.dev", "workers.dev",
    "web.app", "firebaseapp.com", "herokuapp.com", "blogspot.com", "ngrok.io",
    "ngrok-free.app", "trycloudflare.com", "weebly.com", "wixsite.com",
}  # fmt: skip

# Brand label -> official registrable domains. A short, India-focused starting list.
BRANDS = {
    "sbi": {"sbi.co.in", "onlinesbi.sbi", "sbi.bank.in", "sbicard.com"},
    "onlinesbi": {"onlinesbi.sbi", "onlinesbi.com"},
    "hdfcbank": {"hdfcbank.com", "hdfc.bank.in", "hdfcbank.bank.in"},
    "icicibank": {"icicibank.com", "icici.bank.in"},
    "axisbank": {"axisbank.com", "axis.bank.in"},
    "paytm": {"paytm.com", "paytmbank.com"},
    "phonepe": {"phonepe.com"},
    "razorpay": {"razorpay.com"},
    "flipkart": {"flipkart.com"},
    "irctc": {"irctc.co.in"},
    "uidai": {"uidai.gov.in"},
    "digilocker": {"digilocker.gov.in"},
    "incometax": {"incometax.gov.in"},
    "google": {"google.com", "google.co.in", "google.dev"},
    "gmail": {"gmail.com"},
    "youtube": {"youtube.com"},
    "facebook": {"facebook.com"},
    "instagram": {"instagram.com"},
    "whatsapp": {"whatsapp.com", "whatsapp.net"},
    "amazon": {"amazon.com", "amazon.in", "amazon.co.uk"},
    "microsoft": {"microsoft.com"},
    "apple": {"apple.com"},
    "netflix": {"netflix.com"},
    "paypal": {"paypal.com"},
    "github": {"github.com", "github.io"},
    "telegram": {"telegram.org"},
}

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy", "ow.ly",
    "shorturl.at", "tiny.cc", "buff.ly", "rebrand.ly",
}  # fmt: skip
_BAIT = {
    "login", "signin", "verify", "verification", "kyc", "update", "secure", "account", "unlock",
    "suspended", "refund", "reward", "lottery", "winner", "prize", "otp", "wallet", "claim",
}  # fmt: skip
_RISKY_FILE = re.compile(r"\.(apk|exe|msi|scr|bat|cmd|js|vbs|jar|ps1|dmg|iso)$", re.I)
_CONFUSABLE = str.maketrans(
    {
        "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "х": "x", "у": "y", "і": "i", "ј": "j",
        "ѕ": "s", "һ": "h", "ԁ": "d", "ӏ": "l", "к": "k", "м": "m", "т": "t", "в": "b", "н": "h",
        "α": "a", "ο": "o", "ρ": "p", "ν": "v", "ι": "i", "κ": "k", "τ": "t", "ı": "i",
        "0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t", "8": "b",
    }
)  # fmt: skip


def _legacy_ipv4(host: str) -> str | None:
    """Browsers accept forms such as 2130706433, 0x7f.1 and 0177.0.0.1 as IPv4 addresses."""
    if not re.fullmatch(r"(0x[0-9a-f]*|\d+)(\.(0x[0-9a-f]*|\d+)){0,3}\.?", host, re.I):
        return None
    try:
        return socket.inet_ntoa(socket.inet_aton(host.rstrip(".")))
    except OSError as exc:
        raise InvalidUrl("the address is not a valid IP address") from exc


def registrable_domain(host: str) -> str:
    labels = host.split(".")
    if len(labels) <= 2:
        return host
    take = 3 if ".".join(labels[-2:]) in _SUFFIX2 else 2
    return ".".join(labels[-take:])


def parse(raw: str) -> ParsedUrl:
    text = raw.strip()
    if not text or len(text) > MAX_URL:
        raise InvalidUrl("the link is empty or too long")
    if any(unicodedata.category(c) in {"Cc", "Cf", "Zs", "Zl", "Zp"} for c in text):
        raise InvalidUrl("the link contains spaces or hidden characters")
    # Browsers treat "\" as "/" in web links; do the same so both see the same host.
    head, sep, tail = text.partition("?")
    text = head.replace("\\", "/") + sep + tail
    if not re.match(r"^[a-z][a-z0-9+.-]*:", text, re.I) or re.match(
        r"^[^/?#:]+\.[^/?#:]+:\d+(?:[/?#]|$)", text
    ):
        text = "https://" + text.lstrip("/")
    try:
        parts = urlsplit(text)
        port = parts.port
        host = parts.hostname or ""
    except ValueError as exc:
        raise InvalidUrl("the link is not valid") from exc
    scheme = parts.scheme.lower()
    if scheme not in {"http", "https"}:
        raise InvalidUrl(f"'{scheme}:' links are not web pages")
    if not host:
        raise InvalidUrl("the link has no website name")

    ip, obscured = None, False
    if ":" in host:
        try:
            ip = str(ipaddress.ip_address(host.split("%")[0]))
        except ValueError as exc:
            raise InvalidUrl("the address is not a valid IP address") from exc
        ascii_host = display = ip
    else:
        host = unicodedata.normalize("NFKC", host).lower().rstrip(".")
        ip = _legacy_ipv4(host)
        if ip:
            obscured = ip != host
            ascii_host = display = ip
        else:
            try:
                ascii_host = host.encode("idna").decode("ascii")
                display = ascii_host.encode("ascii").decode("idna")
            except UnicodeError as exc:
                raise InvalidUrl("the website name is not valid") from exc
            if not re.fullmatch(r"[a-z0-9_-]+(\.[a-z0-9_-]+)*", ascii_host):
                raise InvalidUrl("the website name is not valid")

    port = port or (443 if scheme == "https" else 80)
    default = 443 if scheme == "https" else 80
    netloc = f"[{ascii_host}]" if ":" in ascii_host else ascii_host
    if port != default:
        netloc += f":{port}"
    return ParsedUrl(
        url=urlunsplit((scheme, netloc, parts.path or "/", parts.query, "")),
        scheme=scheme,
        host=ascii_host,
        display_host=display,
        port=port,
        has_userinfo="@" in parts.netloc,
        ip=ip,
        ip_obscured=obscured,
        domain=ip or registrable_domain(ascii_host),
    )


def skeleton(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(c for c in decomposed if not unicodedata.combining(c))
    return plain.translate(_CONFUSABLE).replace("rn", "m").replace("vv", "w")


def _one_edit(a: str, b: str) -> bool:
    """True if one insert, delete, replace or neighbour swap turns a into b."""
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        swapped = a[i + 1 : i + 2] + a[i : i + 1] + a[i + 2 :]
        return a[i + 1 :] == b[i + 1 :] or swapped == b[i:]
    longer, shorter = (a, b) if len(a) > len(b) else (b, a)
    return longer[i + 1 :] == shorter[i:]


def _scripts(label: str) -> set[str]:
    return {unicodedata.name(c, "?").split()[0] for c in label if c.isalpha()}


def _brand_signal(p: ParsedUrl) -> Signal | None:
    if p.ip or any(p.domain in official for official in BRANDS.values()):
        return None
    display_domain = registrable_domain(p.display_host)
    main = display_domain.split(".")[0]
    main_words = [w for w in main.split("-") if w]
    sub = p.display_host[: -len(display_domain)].strip(".")
    sub_words = [w for w in re.split(r"[.-]", sub) if w]
    for brand in BRANDS:
        target = skeleton(brand)
        for word in {main, *main_words}:
            if word != brand and skeleton(word) == target:
                return Signal("lookalike", 60, f"The name imitates '{brand}' with look-alike letters.")
        if len(brand) >= 6 and any(_one_edit(w, brand) for w in {main, *main_words}):
            return Signal("lookalike", 45, f"The name is one letter away from '{brand}'.")
        if brand in sub_words:
            return Signal(
                "brand_in_subdomain", 45, f"It mentions '{brand}', but the real site is '{p.domain}'."
            )
        if brand in main_words:
            return Signal(
                "brand_in_domain", 30, f"It uses the name '{brand}' but is not a known official site."
            )
    return None


def signals(p: ParsedUrl) -> list[Signal]:
    found: list[Signal] = []

    def add(code: str, points: int, message: str) -> None:
        found.append(Signal(code, points, message))

    if p.has_userinfo:
        add("userinfo", 40, "Text before '@' hides the real website name.")
    if p.ip:
        add("ip_host", 30, "It uses a number address instead of a website name.")
    if p.ip_obscured:
        add("ip_obscured", 30, "The number address is written in a disguised form.")
    if p.host != p.display_host:
        add("punycode", 10, "The name uses international letters. Read it carefully.")
    if any(len(_scripts(label)) > 1 for label in p.display_host.split(".")):
        add("mixed_script", 40, "One word mixes letters from different alphabets.")
    if brand := _brand_signal(p):
        found.append(brand)
    if p.scheme == "http":
        add("no_https", 10, "The connection is not encrypted (http).")
    if p.port not in {80, 443}:
        add("odd_port", 10, f"It uses an unusual port ({p.port}).")
    if p.domain in SHORTENERS:
        add("shortener", 10, "It is a short link, so the real destination is hidden.")
    if not p.ip and p.host.count(".") - p.domain.count(".") >= 3:
        add("deep_subdomain", 15, "It has an unusually long chain of sub-names.")
    if not p.ip and p.host.replace("xn--", "").count("-") >= 3:
        add("many_hyphens", 10, "The name has many hyphens.")

    parts = urlsplit(p.url)
    bait = sorted(_BAIT & set(re.split(r"[^a-z0-9]+", f"{p.host}{parts.path}".lower())))
    if bait:
        add("bait_words", 10, f"It uses words common in scams: {', '.join(bait)}.")
    if _RISKY_FILE.search(parts.path):
        add("risky_file", 20, "It downloads a program or script file.")
    return found

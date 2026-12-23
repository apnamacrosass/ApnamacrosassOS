import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from apna_link import netguard
from apna_link.analyze import InvalidUrl, parse
from apna_link.fetch import MAX_HOPS, Trace, trace
from apna_link.inspector import Inspector
from apna_link.reputation import Blocklist


def codes(url):
    return {r["code"] for r in Inspector().inspect(url).reasons}


@pytest.mark.parametrize(
    "url",
    [
        "https://www.google.com/search?q=login",
        "https://www.sbi.co.in/",
        "https://en.wikipedia.org/wiki/India",
        "https://ncert.nic.in/textbook.php",
        "https://pay.razorpay.com/x",
        "https://apnamacrosass.github.io/apnamacrosass/",
        "example.com",
        "example.com:8080/a",
        "https://हिन्दी.भारत/",
        "https://pineapple.com/",
        "https://grapple.com/",
    ],
)
def test_ordinary_links_are_not_flagged(url):
    assert Inspector().inspect(url).verdict == "no_known_issues"


@pytest.mark.parametrize(
    ("url", "code"),
    [
        ("https://paytm.com@evil.example/", "userinfo"),
        ("https://gооgle.com/", "lookalike"),  # Cyrillic letters
        ("https://g00gle.com/", "lookalike"),
        ("https://rnicrosoft.com/", "lookalike"),
        ("https://flipkrat.com/offer", "lookalike"),
        ("https://hdfcbank.secure-kyc.example/login", "brand_in_subdomain"),
        ("http://sbi-kyc-update.xyz/verify", "brand_in_domain"),
        ("http://2130706433/", "ip_obscured"),
        ("http://192.0.2.7/rewards/app.apk", "risky_file"),
    ],
)
def test_scam_patterns_are_suspicious(url, code):
    report = Inspector().inspect(url)
    assert report.verdict == "suspicious"
    assert code in {r["code"] for r in report.reasons}


def test_shortener_alone_is_only_a_note():
    assert codes("https://bit.ly/abc") == {"shortener"}


@pytest.mark.parametrize(
    "url", ["", "javascript:alert(1)", "data:text/html,x", "https://", "https://a b.com", "x" * 5000]
)
def test_invalid_input_is_could_not_check(url):
    assert Inspector().inspect(url).verdict == "could_not_check"


def test_backslash_is_read_like_a_browser_does():
    assert parse("https://evil.example\\@google.com/").host == "evil.example"


def test_hidden_characters_are_rejected():
    with pytest.raises(InvalidUrl):
        parse("https://goo\u200bgle.com")


@pytest.mark.parametrize(
    "address",
    [
        "127.0.0.1", "10.0.0.1", "192.168.1.1", "172.16.0.1", "169.254.169.254", "100.64.0.1",
        "0.0.0.0", "224.0.0.1", "::1", "fe80::1", "fc00::1", "::ffff:127.0.0.1",
        "64:ff9b::7f00:1", "2002:7f00:1::",
    ],
)  # fmt: skip
def test_internal_addresses_are_not_public(address):  # TC-09
    assert not netguard.is_public(address)


def test_public_address_is_public():
    assert netguard.is_public("8.8.8.8") and netguard.is_public("2606:4700:4700::1111")


def test_one_private_answer_blocks_the_host():
    with pytest.raises(netguard.BlockedAddress):
        netguard.resolve_public("x.example", 443, lambda h, p: ["8.8.8.8", "10.0.0.1"])


def test_unusual_ports_are_blocked():
    with pytest.raises(netguard.BlockedAddress):
        netguard.resolve_public("x.example", 22, lambda h, p: ["8.8.8.8"])


@pytest.mark.parametrize("url", ["http://127.0.0.1/", "http://169.254.169.254/latest/", "http://0x7f.1/"])
def test_real_tracer_refuses_internal_targets(url):  # TC-09
    report = Inspector().inspect(url, online=True)
    assert report.redirects == []
    assert any("Blocked for safety" in n for n in report.notes)


@pytest.fixture
def server():
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append((self.headers["Host"], self.path, self.headers.get("Cookie")))
            target = {
                "/start": "/middle",
                "/middle": "http://final.example:8080/end",
                "/internal": "http://169.254.169.254/latest/meta-data",
                "/loop": "/loop",
                "/script": "javascript:alert(1)",
            }.get(self.path)
            self.send_response(302 if target else 200)
            if target:
                self.send_header("Location", target)
            self.send_header("Set-Cookie", "id=1")
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *args):
            pass

    srv = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield srv.server_port, seen
    srv.shutdown()
    srv.server_close()


@pytest.fixture
def run(server, monkeypatch):
    """Send '*.example' to the test server; every other host uses the real guard."""
    port, seen = server
    import apna_link.fetch as fetch

    real = fetch._request

    def to_test_server(client, p, address):
        if p.host.endswith(".example"):
            from dataclasses import replace

            p = replace(p, port=port)
        return real(client, p, address)

    monkeypatch.setattr(fetch, "_request", to_test_server)

    def resolve(host, prt):
        return "127.0.0.1" if host.endswith(".example") else netguard.resolve_public(host, prt)

    return lambda url: trace(parse(url), resolve), seen


def test_redirect_chain_is_followed_without_cookies(run):
    go, seen = run
    t = go("http://start.example/start")
    assert [h["status"] for h in t.hops] == [302, 302, 200]
    assert t.final_url == "http://final.example:8080/end"
    assert seen[-1][0] == "final.example:8080"
    assert all(cookie is None for _, _, cookie in seen)


def test_redirect_to_metadata_service_is_blocked(run):  # TC-09
    go, seen = run
    t = go("http://start.example/internal")
    assert "Blocked for safety" in t.error
    assert len(seen) == 1


def test_redirect_loop_stops(run):
    go, seen = run
    assert "too many" in go("http://start.example/loop").error
    assert len(seen) == MAX_HOPS + 1


def test_redirect_to_script_is_refused(run):
    assert "invalid" in run[0]("http://start.example/script").error


def test_blocklist_formats_and_subdomains():
    b = Blocklist("t", ["# c", "bad.example", "0.0.0.0 worse.example", "http://ok.example/bad.exe"])
    assert len(b) == 3
    assert b.match(parse("https://a.bad.example/x")) and b.match(parse("worse.example"))
    assert b.match(parse("http://ok.example/bad.exe"))
    assert not b.match(parse("http://ok.example/")) and not b.match(parse("notbad.example"))


def test_known_bad_site_is_never_contacted():
    def fail(p):
        raise AssertionError("contacted")

    r = Inspector(Blocklist("t", ["bad.example"]), fail).inspect("https://bad.example", online=True)
    assert r.verdict == "known_bad"


def test_bad_redirect_target_changes_verdict():
    t = Trace([{"url": "https://a.example/", "status": 302}, {"url": "http://bad.example/", "status": 200}])
    r = Inspector(Blocklist("t", ["bad.example"]), lambda p: t).inspect("a.example", online=True)
    assert r.verdict == "known_bad"


def test_failed_online_check_is_not_reported_as_fine():
    r = Inspector(tracer=lambda p: Trace(error="Could not connect.")).inspect("a.example", online=True)
    assert r.verdict == "could_not_check"


def test_missing_blocklist_is_disclosed():
    assert any("No threat blocklist" in n for n in Inspector().inspect("example.com").notes)


def test_qr_for_good_link_and_refusal_for_bad():
    assert "<svg" in Inspector().qr_svg("https://example.com")[1]
    assert Inspector().qr_svg("https://g00gle.com")[1] is None

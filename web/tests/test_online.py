"""The website in docs/ must give the same answers as the Link Inspector."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from apna_link.inspector import Inspector

ROOT = Path(__file__).parents[2]
LINKS = [
    "https://www.google.com/search?q=login", "https://www.sbi.co.in/", "https://ncert.nic.in/textbook.php",
    "https://pay.razorpay.com/x", "https://apnamacrosass.github.io/apnamacrosass/", "example.com",
    "example.com:8080/a", "https://हिन्दी.भारत/", "https://pineapple.com/", "https://grapple.com/",
    "https://paytm.com@evil.example/", "https://gооgle.com/", "https://g00gle.com/", "https://rnicrosoft.com/",
    "https://flipkrat.com/offer", "https://hdfcbank.secure-kyc.example/login", "http://sbi-kyc-update.xyz/verify",
    "http://2130706433/", "http://0x7f.1/", "http://0177.0.0.1/", "http://192.0.2.7/rewards/app.apk",
    "https://bit.ly/abc", "", "javascript:alert(1)", "data:text/html,x", "https://", "https://a b.com",
    "x" * 5000, "https://evil.example\\@google.com/", "https://goo\u200bgle.com", "http://[::1]/",
    "https://a.b.c.d.example.com/", "https://my-very-long-name.com/", "https://münchen.de/", "HTTPS://WWW.SBI.CO.IN",
    "https://пример.рф/", "https://xn--80ak6aa92e.com/", "https://example.com./", "http://256.1.1.1/",
    "https://例え.jp/", "https://faceb00k-login.web.app/", "//google.com/x", "http://example.com:99999/",
    "https://user:pw@example.com:8443/a.exe?x=1#f", "https://ex%61mple.com/", "mailto:a@b.com",
    "https:google.com",
]  # fmt: skip


def node(code: str, data) -> object:
    if not shutil.which("node"):
        pytest.skip("node is not installed")
    run = subprocess.run(  # noqa: S603
        ["node", "--input-type=module", "-e", code],  # noqa: S607
        input=json.dumps(data), capture_output=True, text=True, check=True, cwd=ROOT / "docs", timeout=60,
    )  # fmt: skip
    return json.loads(run.stdout)


READ = "import fs from 'node:fs'; const data = JSON.parse(fs.readFileSync(0, 'utf8'));"


def test_same_answers_as_the_inspector():
    got = node(
        READ + "import { inspect } from './check.js'; console.log(JSON.stringify(data.map(inspect)))", LINKS
    )
    for link, web in zip(LINKS, got, strict=True):
        r = Inspector().inspect(link)
        assert (web["verdict"], web["score"], web.get("host"), web.get("domain")) == (
            r.verdict, r.score, r.host, r.domain,
        ), link  # fmt: skip
        assert web["reasons"] == r.reasons, link


def test_copied_files_are_current():
    import runpy

    built = runpy.run_path(str(ROOT / "scripts/build_web_rules.py"))["render"]()
    assert (ROOT / "docs/rules.js").read_text("utf-8") == built
    for copy, source in {
        "text.js": "web/apna_web/static/text.js",
        "logo.svg": "branding/logo.svg",
        "wallpaper.svg": "desktop/wallpaper/apna.svg",
    }.items():
        assert (ROOT / "docs" / copy).read_bytes() == (ROOT / source).read_bytes()


def test_calculator():
    sums = [
        "2+3*4",
        "(2+3)×4",
        "10÷4",
        "0.1+0.2",
        "-5+2",
        "200*10%",
        "1/0",
        "2+",
        "alert(1)",
        "1.2.3",
        "",
    ]
    code = "import { calc } from './calc.js';"
    code += "const f = (s) => { try { return calc(s); } catch { return null; } };"
    assert node(READ + code + "console.log(JSON.stringify(data.map(f)))", sums) == [
        "14", "20", "2.5", "0.3", "-3", "20", None, None, None, None, None,
    ]  # fmt: skip

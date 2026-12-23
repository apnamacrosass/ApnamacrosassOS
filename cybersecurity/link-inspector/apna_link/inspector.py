"""Combine offline checks, the local blocklist and an optional redirect trace into one verdict."""

import io
from collections.abc import Callable
from dataclasses import asdict, dataclass, field

import segno

from .analyze import InvalidUrl, ParsedUrl, Signal, parse, signals
from .fetch import Trace, trace
from .reputation import Blocklist

SUSPICIOUS_AT = 40
QR_MAX = 1000


@dataclass
class Report:
    input: str
    verdict: str  # known_bad | suspicious | no_known_issues | could_not_check
    score: int = 0
    url: str | None = None
    host: str | None = None
    domain: str | None = None
    reasons: list[dict] = field(default_factory=list)
    redirects: list[dict] = field(default_factory=list)
    final_url: str | None = None
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


class Inspector:
    def __init__(
        self,
        blocklist: Blocklist | None = None,
        tracer: Callable[[ParsedUrl], Trace] = trace,
    ):
        self.blocklist = blocklist or Blocklist()
        self._trace = tracer

    def inspect(self, raw: str, online: bool = False) -> Report:
        """Check a link. The website is contacted only when online is True."""
        try:
            p = parse(raw)
        except InvalidUrl as exc:
            return Report(raw, "could_not_check", notes=[f"Not a checkable web link: {exc}."])

        found = signals(p)
        listed = self.blocklist.match(p)
        report = Report(raw, "no_known_issues", url=p.url, host=p.display_host, domain=p.domain)
        trace_failed = False

        # Never contact a site that is already known to be bad.
        if online and not listed:
            t = self._trace(p)
            report.redirects, report.final_url = t.hops, t.final_url
            if t.error:
                trace_failed = True
                report.notes.append(t.error)
            for hop in t.hops[1:]:
                q = parse(hop["url"])
                listed = listed or self.blocklist.match(q)
                known = {s.code for s in found}
                found += [
                    Signal(s.code, s.points, f"After redirect: {s.message}")
                    for s in signals(q)
                    if s.code not in known
                ]
            if any(
                a["url"].startswith("https:") and b["url"].startswith("http:")
                for a, b in zip(t.hops, t.hops[1:], strict=False)
            ):
                found.append(Signal("downgrade", 20, "It moves from a secure to an insecure page."))

        report.reasons = [asdict(s) for s in sorted(found, key=lambda s: -s.points)]
        report.score = min(100, sum(s.points for s in found))
        if listed:
            report.verdict = "known_bad"
            report.score = 100
            report.reasons.insert(
                0,
                asdict(Signal("blocklist", 100, f"Listed in blocklist '{self.blocklist.name}'.")),
            )
        elif report.score >= SUSPICIOUS_AT:
            report.verdict = "suspicious"
        elif trace_failed:
            report.verdict = "could_not_check"
        if not len(self.blocklist):
            report.notes.append("No threat blocklist is loaded, so only pattern checks were made.")
        if not online:
            report.notes.append("The website was not contacted.")
        return report

    def qr_svg(self, raw: str) -> tuple[Report, str | None]:
        """Make a QR code. Links with a bad verdict are refused."""
        report = self.inspect(raw)
        if report.verdict != "no_known_issues" or not report.url or len(report.url) > QR_MAX:
            return report, None
        out = io.BytesIO()
        segno.make(report.url, error="m").save(out, kind="svg", scale=6, border=4, light="#ffffff")
        return report, out.getvalue().decode("utf-8")

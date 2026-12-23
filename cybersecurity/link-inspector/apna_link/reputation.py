"""Local blocklist lookup. Nothing about the checked link leaves the computer."""

from pathlib import Path

from .analyze import InvalidUrl, ParsedUrl, parse


class Blocklist:
    """One host or full URL per line; '#' starts a comment. Hosts-file lines also work."""

    def __init__(self, name: str = "local", lines: list[str] | None = None):
        self.name = name
        self.hosts: set[str] = set()
        self.urls: set[str] = set()
        self.skipped = 0
        for line in lines or []:
            entry = line.split("#")[0].strip()
            if not entry:
                continue
            fields = entry.split()
            if len(fields) == 2 and fields[0] in {"0.0.0.0", "127.0.0.1"}:  # noqa: S104
                entry = fields[1]
            try:
                p = parse(entry)
            except InvalidUrl:
                self.skipped += 1
                continue
            if "://" in entry and p.url.split("://", 1)[1] != f"{p.host}/":
                self.urls.add(p.url)
            else:
                self.hosts.add(p.host)

    @classmethod
    def from_file(cls, path: Path) -> "Blocklist":
        return cls(path.name, path.read_text("utf-8", errors="replace").splitlines())

    def __len__(self) -> int:
        return len(self.hosts) + len(self.urls)

    def match(self, p: ParsedUrl) -> bool:
        if p.url in self.urls or p.host in self.hosts:
            return True
        if p.ip:
            return False
        labels = p.host.split(".")
        # A listed parent covers its subdomains, but never a bare suffix such as "com".
        return any(".".join(labels[i:]) in self.hosts for i in range(1, len(labels) - 1))

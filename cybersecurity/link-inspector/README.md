# Link Inspector

**Status: Prototype.** Use `apna-link URL` or the dashboard.

- Offline checks: imitation names, hidden `@` names, disguised IP addresses, mixed alphabets, scam words, risky files.
- Optional online check follows redirects (10 at most) without cookies, JavaScript or page content. Internal addresses are refused at every step.
- Local blocklist from a text file (`--blocklist`), one site per line. No list is included; check a list's licence before use.
- Verdicts: `known_bad`, `suspicious`, `no_known_issues`, `could_not_check`. It never says a link is safe.

## Known limitations

- Scores and the brand list are hand-made, small and not measured on a real phishing data set. Expect misses and false alarms.
- Redirects made by JavaScript or HTML are not seen. Domain age and certificate details are not checked yet.
- The registrable-domain list covers common suffixes only. Behind a mandatory proxy, the online check cannot connect.

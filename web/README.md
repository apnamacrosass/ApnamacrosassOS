# Dashboard

**Status: Prototype.** Plain HTML and JavaScript served on this computer only. The React organisation dashboard in the blueprint is not started.

## Tests

From the repository root, with the three packages, `pytest` and Playwright installed:

```bash
python -m pytest --import-mode=importlib cybersecurity ai web
```

```bash
python web/tests/e2e_server.py & node web/tests/e2e.cjs
```

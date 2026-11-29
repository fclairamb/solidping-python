# SolidPing Python SDK

Official Python SDK for [SolidPing](https://www.solidping.io): manage checks, incidents and status
pages from Python without writing HTTP calls.

Work in progress, not published yet. The target is described in
[fclairamb/solidping#1117](https://github.com/fclairamb/solidping/issues/1117).

```bash
pip install solidping
```

```python
from solidping import SolidPing

sp = SolidPing()  # reads SOLIDPING_URL, SOLIDPING_ORG, SOLIDPING_TOKEN

check = sp.checks.create(name="Website", config={"url": "https://acme.com"})
print(check.slug, check.status)
```

## License

MIT

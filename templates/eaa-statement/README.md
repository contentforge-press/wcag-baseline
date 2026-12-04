# EAA Accessibility Statement — 5 languages

Templates for the statement the European Accessibility Act requires businesses to publish. Fill with `scripts/fill_statement.py`.

| File | Language | Typical market |
|---|---|---|
| `en.md` | English | IE, EU-facing EN sites |
| `de.md` | Deutsch | DE, AT |
| `fr.md` | Français | FR, BE |
| `it.md` | Italiano | IT |
| `es.md` | Español | ES |

## How to use

```bash
python3 scripts/fill_statement.py --lang de --meta meta.json --out out/statement.de.md
```

`meta.json` fields: `client`, `agency`, `site`, `date`, `contact`, `known_limitations`, `next_review`.

## Rules

1. **Never publish before critical findings are fixed.** The statement must describe the real state of the site.
2. **Use "aims to conform", never "is compliant"** unless an independent audit has certified it.
3. **Name a real contact and a response time** you can meet.
4. **List real limitations**; an empty limitations section looks copied and is easy to challenge.
5. **Micro-enterprise exemption**: under the EAA, service providers with fewer than 10 employees and turnover ≤ €2m may fall outside scope. Confirm with local counsel before relying on it — exemptions differ by member state.

## Legal caveat

These are operational templates, not legal advice. Enforcement bodies and required wording differ by member state; have the final version reviewed locally before publication.

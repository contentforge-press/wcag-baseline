# WCAG Baseline

**Turn a website scan into a client-ready, white-label WCAG 2.2 AA report — in one command.**

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![WCAG 2.2 AA](https://img.shields.io/badge/WCAG-2.2%20AA-1f6feb.svg)](https://www.w3.org/TR/WCAG22/)
[![axe-core](https://img.shields.io/badge/engine-axe--core-6f42c1.svg)](https://github.com/dequelabs/axe-core)

Most accessibility tools stop at a JSON export. Agencies cannot send JSON to a client, cannot put their logo on it, and cannot bill for it. This repo closes that gap: scan → evidence → root-cause grouping → client-ready PDF → pre-delivery QA.

Built for web, SEO and Shopify agencies that are being asked about **EAA / ADA** compliance and do not have an in-house accessibility team.

---

## What it produces

1. Executive summary a business owner can read in 60 seconds
2. Findings register with rule, WCAG criterion, level, selector and DOM evidence
3. **Root-cause view** — N findings collapsed into 5–8 shared-component tickets
4. Prioritised remediation roadmap (Now / Next / Then) with re-scan verification
5. EAA accessibility statement draft in EN / DE / FR / IT / ES
6. Screenshot evidence pack
7. Coverage and limitations page (automated ≈ 20–30% of success criteria)
8. Internal QA sheet (Chinese) with number reconciliation and a pre-delivery checklist

See a real output: [sample report](https://contentforge-press.github.io/wcag-baseline/sample-report.html) — an 11-page scan produced a 14-page report. A print-ready PDF is available on request.

---

## Quick start

```bash
git clone https://github.com/contentforge-press/wcag-baseline.git
cd wcag-baseline

npm install                 # axe-core
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium

python3 scripts/scan.py --url https://example.com --max-pages 25 --out out/example
cp examples/meta.example.json out/example/meta.json   # edit client / agency / contact
python3 scripts/build_report.py --scan out/example/scan.json --meta out/example/meta.json --out out/example
python3 scripts/md2pdf.py out/example/report.en.md out/example/report.en.pdf
```

No Chromium download? Point it at a local binary: `CHROME_PATH=/usr/bin/chromium python3 scripts/scan.py ...`

Output:

```
out/example/
├── scan.json          # every finding with selector + DOM snippet
├── report.en.md       # client-ready report
├── report.en.pdf      # white-label PDF
├── internal.zh.md     # internal QA sheet
└── screenshots/
```

---

## How it works

| Step | Script | What happens |
|---|---|---|
| 1. Scan | `scripts/scan.py` | Playwright crawls same-origin pages, injects axe-core (WCAG 2.2 A/AA tags), records selector, DOM snippet, failure summary and screenshot |
| 2. Build | `scripts/build_report.py` | Groups findings by shared component using `data/rules.json`, writes the report and the QA sheet |
| 3. Statement | `scripts/fill_statement.py` | Fills the EAA statement template in EN/DE/FR/IT/ES |
| 4. QA | `scripts/qa_check.py` | Hard-fails on number mismatch, missing evidence, or banned words (`certified`, `fully compliant`, `guaranteed`) |
| 5. PDF | `scripts/md2pdf.py` | A4 PDF, CJK-safe fonts, page numbers, white-label footer |

`data/rules.json` ships with 11 of the most common rules, each mapped to its WCAG criterion, a plain-language explanation, a fix and an effort estimate. Add your own rules by extending that file.

---

## Why "root cause" matters

A raw scan of the demo store returned **114 findings across 11 pages**. Grouped by component, they were **10 tickets** — the image component, the link component, the colour tokens, the form fields. That reframing is what makes the report sellable: the client buys five fixes, not a list of 114 problems.

---

## Coverage and honesty

Automated rules cover an estimated **20–30% of WCAG success criteria by count**. This tool:

- does **not** certify conformance;
- does **not** replace manual keyboard, screen-reader or cognitive testing;
- does **not** provide legal advice;
- excludes authenticated areas, third-party checkout and PDF remediation by default.

The generated report states this on its coverage page, and the QA step blocks overclaiming language.

---

## White-label and commercial use

MIT licensed. You can:

- remove every mention of this repo and ship the report under your own brand;
- sell the report to your clients at your own price;
- modify the templates, rules and report structure.

If you would rather not run it yourself, we deliver done-for-you reports: **from ¥1,499 (first order; standard ¥1,999), 48 hours, your logo, your client, your invoice.** Open an issue with the `sample request` template and we will send a 3-page sample for one of your client sites.

| Tier | Scope | Turnaround | Partner price (CNY) |
|---|---|---|---|
| First order | ≤25 pages | 48 h | ¥1,499 |
| Baseline 25 | ≤25 pages | 48 h | ¥1,999 |
| Baseline 50 + EAA | ≤50 pages + statement (5 languages) | 48 h | ¥3,499 |
| Monitoring | Monthly re-scan + change alerts | monthly | ¥599/site |

---

## FAQ

**Is this a WCAG certification?**
No. It is an automated baseline with evidence. Certification requires a manual audit by a qualified auditor.

**Does it cover the European Accessibility Act?**
It produces an EAA-format accessibility statement and a baseline audit to support it. The statement must reflect the actual state of the site; publish only after critical findings are fixed.

**Does it work on Shopify?**
Yes for storefront pages. Shopify-controlled checkout is outside the scope and the report says so.

**Why not just use axe DevTools or Lighthouse?**
Those give you data. This gives you the client document, the component-level root cause, the statement and the QA gate — the parts agencies actually bill for.

**Can I use it in CI?**
`scan.py` exits non-zero only on crawl failure today. A CI mode with a findings threshold is on the roadmap.

---

## Repo layout

```
scripts/        scan, build, QA, PDF, statement
data/           rules.json (WCAG mapping + fixes + effort)
templates/      EAA statements (EN/DE/FR/IT/ES)
examples/       meta template, internal QA sheet
site/           static landing page (GitHub Pages ready)
```

## License

MIT. axe-core is MPL-2.0 and is used as a dependency. This project is not affiliated with Deque Systems.

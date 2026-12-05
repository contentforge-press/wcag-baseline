---
name: wcag-baseline
description: Produce a white-label WCAG 2.2 AA baseline report for a client website — scan, root-cause grouping, client-ready PDF, EAA accessibility statement, and a pre-delivery QA gate. Use when asked for an accessibility audit report, a11y baseline, WCAG compliance document, EAA statement, or a white-label audit an agency can resell.
license: MIT
metadata:
  version: "0.1"
---

# WCAG Baseline

Turn a scan into a document an agency can put its logo on, send to its client, and bill for.

## When to use

- An agency asks for a white-label accessibility report.
- A client asks "is our site EAA / ADA compliant?" and needs a baseline answer.
- You need an EAA-format accessibility statement backed by evidence.
- You need a repeatable monthly accessibility report for a portfolio of sites.

Do **not** use it to certify conformance or to replace a manual audit.

## Inputs

Required: site URL, page cap (default 25), agency name, client name, contact email.
Optional: brand colours/logo, delivery language, EAA statement language, deadline.

## Workflow

1. **Scan**

   ```bash
   npm install
   python3 scripts/scan.py --url <URL> --max-pages 25 --out out/<client>
   ```

   Emits `scan.json`: every finding with rule id, WCAG criterion, level, selector, DOM snippet, screenshot.

2. **Build the report**

   ```bash
   python3 scripts/build_report.py --scan out/<client>/scan.json \
     --meta out/<client>/meta.json --out out/<client>
   ```

   `meta.json` follows `examples/meta.example.json`. Output: `report.en.md` + `internal.zh.md`.

3. **Fill the EAA statement** (if in scope)

   ```bash
   python3 scripts/fill_statement.py --lang de --meta out/<client>/meta.json \
     --out out/<client>/statement.de.md
   ```

   Languages: `en`, `de`, `fr`, `it`, `es`.

4. **QA — do not skip**

   ```bash
   python3 scripts/qa_check.py --scan out/<client>/scan.json --report out/<client>/report.en.md
   ```

   Hard-fails on number mismatch, missing evidence, or banned words (`certified`, `fully compliant`, `guaranteed`, `ADA approved`).

5. **PDF**

   ```bash
   python3 scripts/md2pdf.py out/<client>/report.en.md out/<client>/report.en.pdf "Accessibility Baseline — <client>"
   ```

## Report structure

1. Executive summary (one page, numbers + bottom line)
2. Scope and method (what was and was not scanned)
3. Findings overview (impact + WCAG principle + rule table)
4. Findings by component (evidence + why + fix)
5. Root-cause view (N findings → 5–8 tickets)
6. Remediation roadmap (Now / Next / Then + verification)
7. Accessibility statement draft (EAA format)
8. Coverage and disclaimer
9. Appendix A: page-by-page matrix
10. Appendix B: full findings register (up to 300 rows)
11. Appendix C: glossary

## Hard rules

- **Never claim certification.** Use "baseline", "aims to conform", "automated evidence".
- **Every finding needs evidence**: rule id + WCAG criterion + selector + DOM snippet. Anything without evidence goes under "manual observations".
- **State coverage**: automated rules cover roughly 20–30% of success criteria by count. Do not quote the 57% issue-count figure as if it were criterion coverage.
- **No legal conclusions.** Do not say whether a site is illegal or predict settlement amounts.
- **Do not implement fixes.** The report prescribes; remediation is a separate engagement.
- **Client ownership stays with the agency.** Never contact the end client.

## Scope limits

- Public pages only; no authenticated areas.
- Third-party checkout (including Shopify checkout) is out of scope and must be named as such.
- PDFs, native apps and cognitive-load testing are out of scope.
- Manual keyboard, screen-reader and zoom testing are a separate service.

## Commercial delivery

If the agency does not want to run the tooling, deliver done-for-you: from ¥1,499 (first order; standard ¥1,999), 48 hours, white-label, client and invoice stay with the agency. See `README.md`.

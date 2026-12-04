#!/usr/bin/env python3
"""Fill an EAA accessibility statement template.
Usage: python3 scripts/fill_statement.py --lang de --meta meta.json --out out/statement.de.md
"""
import argparse, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = {"en", "de", "fr", "it", "es"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", required=True, choices=sorted(LANGS))
    ap.add_argument("--meta", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    meta = json.loads(Path(a.meta).read_text())
    tpl = (ROOT / "templates" / "eaa-statement" / f"{a.lang}.md").read_text()
    vals = {
        "client": meta.get("client", "[Client]"),
        "agency": meta.get("agency", "[Agency]"),
        "site": meta.get("site", "[site]"),
        "date": meta.get("date", ""),
        "contact": meta.get("contact", "[email]"),
        "known_limitations": meta.get("known_limitations",
            "Third-party checkout and embedded widgets have not been fully tested; PDF documents may not be accessible."),
        "next_review": meta.get("next_review", "12 months from the statement date"),
    }
    out = tpl
    for k, v in vals.items():
        out = out.replace("{{" + k + "}}", str(v))
    left = re.findall(r"\{\{\w+\}\}", out)
    if left:
        raise SystemExit(f"unfilled placeholders: {left}")
    Path(a.out).write_text(out)
    print(f"{a.out} ({len(out)} chars)")


if __name__ == "__main__":
    main()

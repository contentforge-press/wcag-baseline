#!/usr/bin/env python3
"""Pre-delivery QA for a white-label a11y report. Fails loudly; exit code 1 if any hard check fails."""
import argparse, json, re, sys
from pathlib import Path

BANNED = ["fully compliant", "certified", "guaranteed", "ada approved", "wcag certified",
          "100% compliant", "guarantees compliance"]
REQUIRED = ["20–30%", "baseline"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", required=True)
    ap.add_argument("--report", required=True)
    a = ap.parse_args()

    scan = json.loads(Path(a.scan).read_text())
    rep = Path(a.report).read_text().lower()
    hard, soft = [], []

    total = scan["summary"]["total_nodes"]
    if str(total) not in rep:
        hard.append(f"报告未出现扫描总问题数 {total}")

    for impact in scan["summary"]["by_impact"]:
        if impact.lower() not in rep:
            soft.append(f"报告未提及影响等级 {impact}")

    rules = list(scan["summary"]["by_rule"])[:5]
    missing = [r for r in rules if r.lower() not in rep]
    if missing:
        hard.append(f"Top 规则未在报告出现: {missing}")

    for w in BANNED:
        if w in rep:
            hard.append(f"出现禁用词: {w}")

    for w in REQUIRED:
        if w not in rep:
            hard.append(f"缺少必要声明: {w}")

    if "evidence" not in rep:
        hard.append("缺少 evidence 段落")

    print(f"pages={scan['pages_scanned']} nodes={total} rules={len(scan['summary']['by_rule'])}")
    for s in soft:
        print("WARN", s)
    if hard:
        print("\nFAIL")
        for h in hard:
            print(" -", h)
        sys.exit(1)
    print("\nPASS: 数字一致、证据在场、无禁用词、覆盖声明完整")

if __name__ == "__main__":
    main()

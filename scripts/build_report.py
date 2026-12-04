#!/usr/bin/env python3
"""Build a client-ready white-label report + internal QA sheet from scan.json.

Usage:
  python3 scripts/build_report.py --scan out/site/scan.json --meta meta.json --out out/site
meta.json: {"agency":"...","client":"...","site":"...","date":"2026-12-04","contact":"...","prepared_by":"..."}
"""
import argparse, json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = json.loads((ROOT / "data" / "rules.json").read_text())

PRINCIPLES = {"1": "Perceivable", "2": "Operable", "3": "Understandable", "4": "Robust"}


def kb(rule_id):
    return RULES.get(rule_id, {
        "wcag": "", "level": "", "component": "Other",
        "zh_title": rule_id, "en_title": rule_id,
        "zh_why": "", "en_why": "", "zh_fix": "", "en_fix": "", "hours": 0.5,
    })


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scan", required=True)
    ap.add_argument("--meta", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    scan = json.loads(Path(a.scan).read_text())
    meta = json.loads(Path(a.meta).read_text())
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    pages = [p for p in scan["pages"] if "error" not in p]
    stats = scan["summary"]
    total = stats["total_nodes"]
    critical = stats["by_impact"].get("critical", 0)
    serious = stats["by_impact"].get("serious", 0)
    moderate = stats["by_impact"].get("moderate", 0)
    minor = stats["by_impact"].get("minor", 0)

    # rule -> pages/evidence
    rule_pages = defaultdict(set)
    evidence = defaultdict(list)
    principle_nodes = defaultdict(int)
    for p in pages:
        for v in p["violations"]:
            rid = v["id"]
            rule_pages[rid].add(p["url"])
            criterion = v.get("criterion") or kb(rid)["wcag"]
            principle_nodes[criterion[:1]] += v["node_count"]
            if len(evidence[rid]) < 2 and v["nodes"]:
                n = v["nodes"][0]
                evidence[rid].append((p["url"], n["target"], n["html"]))

    rules_sorted = sorted(stats["by_rule"].items(), key=lambda x: -x[1])

    comp_nodes, comp_rules, comp_hours = defaultdict(int), defaultdict(list), defaultdict(float)
    for rid, count in rules_sorted:
        c = kb(rid)["component"]
        comp_nodes[c] += count
        comp_rules[c].append(rid)
        comp_hours[c] += kb(rid)["hours"]
    comps_sorted = sorted(comp_nodes.items(), key=lambda x: -x[1])
    total_hours = sum(comp_hours.values())

    # manual observations
    manual = []
    for p in pages:
        if p.get("h1_count", 1) == 0:
            manual.append(f"No `<h1>` on {p['url']}")
    manual = sorted(set(manual))[:5]

    title = f"Accessibility Baseline Report — {meta['client']}"
    L = []
    L += [f"# {title}", "",
          f"**Prepared for:** {meta['agency']}  ",
          f"**Prepared by:** {meta.get('prepared_by', '')}  ",
          f"**Site:** {meta['site']}  ",
          f"**Date:** {meta['date']}  ",
          f"**Standard:** WCAG 2.2 Level AA (automated rules)", "",
          "> White-label document. Replace the agency name, logo and colours before delivery. "
          "This is an automated baseline, not a conformance certification.", "", "---", ""]

    L += ["## 1. Executive summary", "",
          "| Item | Result |", "|---|---|",
          f"| Pages scanned | {len(pages)} |",
          f"| Issue instances | **{total}** |",
          f"| Critical (blocks a task) | {critical} |",
          f"| Serious (major friction) | {serious} |",
          f"| Moderate / minor | {moderate + minor} |",
          f"| Distinct rules triggered | {len(rules_sorted)} |",
          f"| Shared components responsible | {len(comps_sorted)} |",
          f"| Estimated remediation | **{total_hours:.1f} developer hours** |", "",
          f"**Bottom line:** {total} instances trace back to {len(comps_sorted)} shared components. "
          f"Fixing those components clears the findings at the source instead of patching page by page.", "",
          "**What this is not:** an automated baseline, not a manual WCAG conformance audit. "
          "Automated rules cover roughly 20–30% of success criteria; keyboard-only and screen-reader "
          "journeys require the manual add-on.", "", "---", ""]

    L += ["## 2. Scope and method", "",
          "- Engine: axe-core 4.x, WCAG 2.2 A/AA rule tags, rendered in headless Chromium via Playwright.",
          f"- Pages: {len(pages)} same-origin pages reached from the homepage navigation.",
          "- Evidence captured per finding: CSS selector, DOM snippet, failure summary, viewport screenshot.",
          "- Not covered: authenticated areas, third-party checkout, PDFs, screen-reader output, cognitive-load testing.",
          "- Automated coverage is estimated at 20–30% of success criteria by count; it is not a certification.", "", "---", ""]

    L += ["## 3. Findings overview", "",
          "| Impact | Instances | Share |", "|---|---|---|"]
    for k in ["critical", "serious", "moderate", "minor"]:
        n = stats["by_impact"].get(k, 0)
        if n:
            L.append(f"| {k.capitalize()} | {n} | {n / total * 100:.0f}% |")
    L += ["", "| WCAG principle | Instances |", "|---|---|"]
    for k in "1234":
        n = principle_nodes.get(k, 0)
        if n:
            L.append(f"| {PRINCIPLES[k]} ({k}.x) | {n} |")
    L += ["", "| Rule | WCAG | Level | Instances | Pages |", "|---|---|---|---|---|"]
    for rid, count in rules_sorted:
        k = kb(rid)
        L.append(f"| `{rid}` | {k['wcag']} | {k['level']} | {count} | {len(rule_pages[rid])} |")
    L += ["", "---", ""]

    L += ["## 4. Findings by component", ""]
    for comp, nodes in comps_sorted:
        L += [f"### {comp} — {nodes} instance{'s' if nodes != 1 else ''}, ~{comp_hours[comp]:.1f}h", ""]
        for rid in comp_rules[comp]:
            if rid not in stats["by_rule"]:
                continue
            k = kb(rid)
            n = stats["by_rule"][rid]
            L += [f"**`{rid}` · WCAG {k['wcag']} {k['level']} · {n} instance{'s' if n != 1 else ''}**", "",
                  f"{k['en_title']}. {k['en_why']}", ""]
            L += ["**Evidence**", ""]
            for url, sel, html in evidence.get(rid, [])[:2]:
                L += [f"`{url}`", "", "```html", f"{html[:220]}", "```", "",
                      f"Selector: `{sel[:100]}`", ""]
            L += ["", f"*Fix:* {k['en_fix']}", ""]
    L += ["---", ""]

    L += ["## 5. Root-cause view", "",
          "| Shared component | Instances | Est. hours |", "|---|---|---|"]
    for comp, nodes in comps_sorted:
        L.append(f"| {comp} | {nodes} | {comp_hours[comp]:.1f} |")
    L += [f"| **Total** | **{total}** | **{total_hours:.1f}** |", "", "---", ""]

    now, nextc = [], []
    for c, nodes in comps_sorted:
        has_critical = any(stats["by_rule"].get(r, 0) and
                           any(v["impact"] == "critical" for p in pages for v in p["violations"] if v["id"] == r)
                           for r in comp_rules[c])
        if has_critical or nodes >= max(20, total * 0.15):
            now.append(c)
        else:
            nextc.append(c)
    L += ["## 6. Remediation roadmap", "",
          "**Now (this sprint)** — " + (", ".join(now[:4]) if now else "critical form and image fixes"),
          "", "**Next (this month)** — " + (", ".join(nextc[:4]) if nextc else "remaining component fixes"),
          "", "**Then (next release)** — heading structure, focus-visible states, keyboard pass on the checkout path.",
          "", "**Verify** — re-run the same rule set after fixes; the same rule IDs should report zero.", "", "---", ""]

    L += ["## 7. Accessibility statement (draft, EAA format)", "",
          f"> {meta['agency']} is committed to making {meta['client']}'s website accessible to all users. "
          f"This site aims to conform to WCAG 2.2 Level AA and, where applicable, the European Accessibility Act "
          f"(Directive (EU) 2019/882). An automated baseline audit was completed on {meta['date']}; known "
          f"limitations are listed below. For accessibility issues, contact {meta.get('contact', '[email]')}. "
          f"We aim to respond within 5 business days.",
          ">",
          "> Known limitations: third-party checkout and embedded widgets are outside the scope of this baseline; "
          "PDF documents have not yet been remediated.", "",
          "*Statements must reflect the actual state of the site. Do not publish before critical findings are fixed.*", "", "---", ""]

    L += ["## 8. Coverage and disclaimer", "",
          "This report is an automated baseline produced with axe-core. It identifies rule-detectable barriers and "
          "does not certify WCAG conformance. Automated testing covers an estimated 20–30% of success criteria by count; "
          "it does not replace manual keyboard, screen-reader or cognitive testing. Legal advice is not included. "
          "Re-scan cadence: monthly, or after any theme, app or template change.", ""]

    if manual:
        L += ["### Manual observations (not rule violations)", ""]
        L += [f"- {m}" for m in manual] + [""]

    L += ["---", "", "## Appendix A — Page-by-page matrix", "",
          "| Page | Rules | Instances |", "|---|---|---|"]
    for pg in pages:
        L.append(f"| `{pg['url']}` | {len(pg['violations'])} | "
                 f"{sum(v['node_count'] for v in pg['violations'])} |")
    L += ["", "---", "", "## Appendix B — Full findings register", "",
          "Every rule-detectable instance, with selector for developer hand-off.", "",
          "| # | Page | Rule | WCAG | Selector |", "|---|---|---|---|---|"]
    i = 0
    for pg in pages:
        for v in pg["violations"]:
            for n in v["nodes"]:
                i += 1
                if i > 300:
                    break
                sel = n["target"].replace("|", "\\|")[:90]
                L.append(f"| {i} | `{pg['url'].split('/')[-1] or '/'}` | `{v['id']}` | "
                         f"{v.get('criterion') or kb(v['id'])['wcag']} | `{sel}` |")
            if i > 300:
                break
        if i > 300:
            break
    L += ["", f"*{i} of {total} instances listed; the remainder follows the same rule and component pattern.*", "",
          "---", "", "## Appendix C — Glossary", "",
          "- **WCAG 2.2 AA** — the conformance level referenced by the ADA (US) and EN 301 549 / EAA (EU).",
          "- **axe-core** — the open-source rule engine used by Chrome Lighthouse, Microsoft and the US government.",
          "- **Selector** — the CSS path a developer uses to locate the exact element in the codebase.",
          "- **Baseline** — an automated evidence set, not a certification of conformance.",
          "- **Critical / serious** — axe impact levels: blocks a task / major friction.", ""]

    (out / "report.en.md").write_text("\n".join(L))

    # internal sheet
    I = [f"# 内部复核单 — {meta['client']}", "",
         f"- 扫描：{len(pages)} 页 / {total} 处 / critical {critical} / serious {serious}",
         f"- 规则：{len(rules_sorted)} 类；组件：{len(comps_sorted)} 个；预估 {total_hours:.1f} 小时",
         f"- 生成日期：{meta['date']}", "", "## 数字核对", "",
         "| 项 | 报告里的数 | 扫描 JSON |", "|---|---|---|",
         f"| 总实例 | {total} | {stats['total_nodes']} |",
         f"| 页数 | {len(pages)} | {scan['pages_scanned']} |", "",
         "## 交付前必查", "",
         "1. 每条发现都有 selector + DOM 片段，无编造。",
         "2. 没有 certified / fully compliant / guaranteed 字样。",
         "3. 覆盖声明写了 20–30%，不是认证。",
         "4. 客户 logo、主色、联系方式已替换。",
         "5. 手动观察与规则问题分开列。",
         "6. critical 项必须在 roadmap 的 Now 段。", "",
         "## 需要人工判断的点", "",
         "- 根因归组是否合理（同一组件是否被拆成两个）。",
         "- 是否存在平台不可控区域（Shopify checkout 等），需在 scope 里排除。",
         "- 客户所在司法辖区（EU/US）决定声明模板用哪版。", ""]
    (out / "internal.zh.md").write_text("\n".join(I))
    print(f"{out}/report.en.md  ({len(L)} lines)")
    print(f"{out}/internal.zh.md")


if __name__ == "__main__":
    main()

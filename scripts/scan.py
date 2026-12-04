#!/usr/bin/env python3
"""
White-label accessibility baseline scanner.
Crawls a site, runs axe-core (WCAG 2.2 AA tags), writes structured evidence.

Usage:
  python3 scripts/scan.py --url https://example.com --max-pages 50 --out out/demo

Output:
  out/demo/scan.json        machine-readable findings
  out/demo/summary.md       internal triage summary
  out/demo/screenshots/*.png
"""
import argparse, json, os, re, sys, time, urllib.parse
from datetime import datetime, timezone
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
AXE = ROOT / "node_modules" / "axe-core" / "axe.min.js"
TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
SKIP_EXT = (".pdf", ".jpg", ".jpeg", ".png", ".gif", ".svg", ".zip", ".mp4",
            ".css", ".js", ".xml", ".ico", ".webp", ".woff", ".woff2")


def criterion_from_tags(tags):
    """axe tags like wcag143 -> 1.4.3 ; wcag2411 -> 2.4.11"""
    for t in tags:
        m = re.fullmatch(r"wcag(\d)(\d)(\d+)", t)
        if m:
            return f"{m.group(1)}.{m.group(2)}.{m.group(3)}"
    return ""


def level_from_tags(tags):
    for t in tags:
        if t.endswith("aa"):
            return "AA"
    for t in tags:
        if t.endswith("a"):
            return "A"
    return ""


def norm(url):
    p = urllib.parse.urlparse(url)
    return urllib.parse.urlunparse((p.scheme, p.netloc, p.path.rstrip("/") or "/", "", p.query, ""))


def collect_links(page, base):
    hrefs = page.eval_on_selector_all(
        "a[href]", "els => els.map(e => e.href)"
    )
    out = []
    for h in hrefs:
        if not h or h.startswith(("mailto:", "tel:", "javascript:", "#")):
            continue
        p = urllib.parse.urlparse(h)
        if p.netloc != urllib.parse.urlparse(base).netloc:
            continue
        if p.path.lower().endswith(SKIP_EXT):
            continue
        out.append(norm(h.split("#")[0]))
    return out


def scan_page(page, url, shot_path):
    page.goto(url, wait_until="domcontentloaded", timeout=30000)
    try:
        page.wait_for_load_state("networkidle", timeout=8000)
    except Exception:
        pass
    page.add_script_tag(content=AXE.read_text())
    res = page.evaluate(
        """async (tags) => await axe.run(document, {
            runOnly: {type: 'tag', values: tags},
            resultTypes: ['violations', 'incomplete']
        })""",
        TAGS,
    )
    meta = page.evaluate("""() => ({
        title: document.title,
        lang: document.documentElement.lang || '',
        h1: document.querySelectorAll('h1').length,
        viewport: !!document.querySelector('meta[name=viewport]')
    })""")
    try:
        page.screenshot(path=shot_path, full_page=False)
    except Exception:
        pass

    violations = []
    for v in res.get("violations", []):
        nodes = []
        for n in v.get("nodes", [])[:12]:
            nodes.append({
                "target": " ".join(n.get("target", [])),
                "html": (n.get("html") or "")[:400],
                "failure": (n.get("failureSummary") or "")[:400],
            })
        violations.append({
            "id": v["id"],
            "impact": v.get("impact") or "minor",
            "help": v.get("help"),
            "description": v.get("description"),
            "criterion": criterion_from_tags(v.get("tags", [])),
            "level": level_from_tags(v.get("tags", [])),
            "node_count": len(v.get("nodes", [])),
            "nodes": nodes,
        })
    return meta, violations, len(res.get("incomplete", []))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--max-pages", type=int, default=50)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if not AXE.exists():
        sys.exit(f"axe-core not found at {AXE}. Run: npm i axe-core")

    out = Path(args.out)
    (out / "screenshots").mkdir(parents=True, exist_ok=True)

    start = norm(args.url)
    queue, seen, pages = [start], {start}, []

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=os.environ.get("CHROME_PATH") or None,
            args=["--no-sandbox", "--disable-dev-shm-usage"],
        )
        ctx = browser.new_context(viewport={"width": 1366, "height": 900},
                                  user_agent="Mozilla/5.0 (compatible; A11yBaseline/1.0)")
        page = ctx.new_page()

        idx = 0
        while queue and len(pages) < args.max_pages:
            url = queue.pop(0)
            idx += 1
            shot = out / "screenshots" / f"{idx:02d}.png"
            try:
                meta, violations, review = scan_page(page, url, str(shot))
                links = collect_links(page, start)
            except Exception as e:
                pages.append({"url": url, "error": str(e)[:300]})
                print(f"[{idx}] ERR {url} :: {str(e)[:120]}")
                continue

            for l in links:
                if l not in seen and len(seen) < args.max_pages * 3:
                    seen.add(l)
                    queue.append(l)

            pages.append({
                "url": url,
                "title": meta["title"],
                "lang": meta["lang"],
                "h1_count": meta["h1"],
                "has_viewport": meta["viewport"],
                "screenshot": str(shot.relative_to(out)) if shot.exists() else "",
                "violations": violations,
                "needs_review": review,
            })
            print(f"[{idx}] {url} -> {len(violations)} rules / "
                  f"{sum(v['node_count'] for v in violations)} nodes")

        browser.close()

    ok = [p for p in pages if "error" not in p]
    by_rule, by_impact = {}, {}
    for pg in ok:
        for v in pg["violations"]:
            by_rule[v["id"]] = by_rule.get(v["id"], 0) + v["node_count"]
            by_impact[v["impact"]] = by_impact.get(v["impact"], 0) + v["node_count"]

    data = {
        "site": urllib.parse.urlparse(start).netloc,
        "start_url": start,
        "scanned_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "engine": "axe-core (WCAG 2.2 AA tags) + Playwright",
        "pages_requested": args.max_pages,
        "pages_scanned": len(ok),
        "summary": {
            "total_nodes": sum(by_impact.values()),
            "by_impact": dict(sorted(by_impact.items(), key=lambda x: -x[1])),
            "by_rule": dict(sorted(by_rule.items(), key=lambda x: -x[1])),
        },
        "pages": pages,
    }
    (out / "scan.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))

    lines = [
        f"# Scan summary — {data['site']}",
        "",
        f"- 扫描时间：{data['scanned_at']}",
        f"- 页面：{data['pages_scanned']}/{args.max_pages}",
        f"- 问题节点：{data['summary']['total_nodes']}",
        f"- 影响分布：{data['summary']['by_impact']}",
        "",
        "| 规则 | 节点数 |",
        "|---|---|",
    ]
    for k, v in list(data["summary"]["by_rule"].items())[:20]:
        lines.append(f"| {k} | {v} |")
    lines += ["", "> 自动扫描按成功标准计覆盖率约 20–30%，不能等同于 WCAG 合规认证。"]
    (out / "summary.md").write_text("\n".join(lines))
    print(f"\nDone: {out}/scan.json")


if __name__ == "__main__":
    main()

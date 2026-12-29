#!/usr/bin/env python3
"""Dated scoop search over arXiv.

Runs a list of date-sorted queries, dedups hits by arXiv ID, and writes a dated candidate
table plus per-query hit counts. The per-query counts are the useful part: a query
returning 0 means your vocabulary is wrong, not that the area is empty, and a query
returning 200 is too broad to inform anything. Iterating on the query list is the work.

Every ID this emits came from the arXiv API, which is the point -- IDs recalled from
memory are frequently fabricated, and one bad reference can sink a paper.

Usage:
    python arxiv_scoop.py --queries queries.txt --since 2026-09-01 \
        --out docs/scoop-candidates.md [--json docs/scoop-candidates.json]

queries.txt: one arXiv API search_query per line; blank lines and '#' comments ignored.
    all:"KV cache" AND all:"disk"
    abs:"prefix cache" AND abs:(cost OR dollar OR price)
    cat:cs.DC AND abs:"LLM serving" AND abs:"admission control"

Stdlib only. Sleeps 3s between calls per arXiv's requested rate -- don't lower it, you
will get throttled and the whole sweep will take longer.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime

API = "http://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom"}
RATE_SLEEP = 3.0


def load_queries(path: str) -> list[str]:
    out = []
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if line and not line.startswith("#"):
                out.append(line)
    return out


def fetch(query: str, max_results: int, retries: int = 3) -> list[dict]:
    """One date-sorted query. Returns parsed entries, newest first."""
    params = urllib.parse.urlencode(
        {
            "search_query": query,
            "start": 0,
            "max_results": max_results,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }
    )
    url = f"{API}?{params}"
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=60) as resp:
                return parse(resp.read())
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
            if attempt == retries - 1:
                print(f"  ! failed after {retries} tries: {exc}", file=sys.stderr)
                return []
            wait = RATE_SLEEP * (attempt + 2)
            print(f"  . retry in {wait:.0f}s ({exc})", file=sys.stderr)
            time.sleep(wait)
    return []


def parse(xml_bytes: bytes) -> list[dict]:
    root = ET.fromstring(xml_bytes)
    entries = []
    for e in root.findall("a:entry", NS):
        raw_id = (e.findtext("a:id", default="", namespaces=NS) or "").strip()
        m = re.search(r"abs/(.+?)(?:v\d+)?$", raw_id)
        if not m:
            continue
        published = (e.findtext("a:published", default="", namespaces=NS) or "")[:10]
        entries.append(
            {
                "id": m.group(1),
                "title": " ".join(
                    (e.findtext("a:title", default="", namespaces=NS) or "").split()
                ),
                "published": published,
                "updated": (e.findtext("a:updated", default="", namespaces=NS) or "")[:10],
                "authors": [
                    a.findtext("a:name", default="", namespaces=NS)
                    for a in e.findall("a:author", NS)
                ][:4],
                "categories": [
                    c.get("term") for c in e.findall("a:category", NS) if c.get("term")
                ],
                "summary": " ".join(
                    (e.findtext("a:summary", default="", namespaces=NS) or "").split()
                ),
                "url": f"https://arxiv.org/abs/{m.group(1)}",
            }
        )
    return entries


def in_window(entry: dict, since: date | None, until: date | None) -> bool:
    try:
        pub = datetime.strptime(entry["published"], "%Y-%m-%d").date()
    except ValueError:
        return False
    if since and pub < since:
        return False
    if until and pub > until:
        return False
    return True


def parse_day(s: str | None) -> date | None:
    return datetime.strptime(s, "%Y-%m-%d").date() if s else None


def write_markdown(path: str, papers: list[dict], counts: list[tuple[str, int, int]],
                   since, until, searched_on: str) -> None:
    n_q = len(counts)
    lines = [
        "# Scoop search candidates",
        "",
        f"**Searched:** {searched_on} · **Window:** {since or 'any'} to {until or 'today'}",
        f"**{n_q} date-sorted queries returned {len(papers)} distinct papers in window.**",
        "",
        "Next step: rank by threat to the *narrowed* claim, read the top 3-5 in full, then",
        "label scoop risk separately for the broad and narrowed claims",
        "(see `references/scoop-search.md` §6).",
        "",
        "## Per-query hit counts",
        "",
        "A 0 means your vocabulary is wrong, not that the area is empty. A very large count",
        "means the query is too broad to inform anything. Rewrite both kinds and re-run.",
        "",
        "| # | Query | Returned | In window |",
        "|---|---|---|---|",
    ]
    for i, (q, total, kept) in enumerate(counts, 1):
        flag = " ⚠️" if total == 0 else ""
        lines.append(f"| {i} | `{q}`{flag} | {total} | {kept} |")

    lines += [
        "",
        "## Distinct papers, newest first",
        "",
        "| Published | arXiv | Title | Cats | Threat to narrowed claim |",
        "|---|---|---|---|---|",
    ]
    for p in papers:
        title = p["title"].replace("|", "\\|")
        cats = ", ".join(p["categories"][:2])
        lines.append(
            f"| {p['published']} | [{p['id']}]({p['url']}) | {title} | {cats} | _TODO: high/med/low_ |"
        )

    lines += ["", "## Abstracts", ""]
    for p in papers:
        lines += [
            f"### {p['id']} — {p['title']}",
            f"*{p['published']} · {', '.join(p['authors'])}* · <{p['url']}>",
            "",
            p["summary"],
            "",
        ]

    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--queries", required=True, help="file of search_query lines")
    ap.add_argument("--since", help="YYYY-MM-DD lower bound on submission date")
    ap.add_argument("--until", help="YYYY-MM-DD upper bound on submission date")
    ap.add_argument("--max-per-query", type=int, default=50)
    ap.add_argument("--out", required=True, help="markdown output path")
    ap.add_argument("--json", dest="json_out", help="optional JSON output path")
    args = ap.parse_args()

    since, until = parse_day(args.since), parse_day(args.until)
    queries = load_queries(args.queries)
    if not queries:
        print("No queries found.", file=sys.stderr)
        return 1
    if len(queries) < 20:
        print(f"Note: {len(queries)} queries. The protocol targets ~25 -- fewer and you "
              f"risk missing a near-duplicate.", file=sys.stderr)

    seen: dict[str, dict] = {}
    counts: list[tuple[str, int, int]] = []

    for i, q in enumerate(queries, 1):
        print(f"[{i}/{len(queries)}] {q}", file=sys.stderr)
        entries = fetch(q, args.max_per_query)
        kept = 0
        for e in entries:
            if not in_window(e, since, until):
                continue
            kept += 1
            if e["id"] not in seen:
                e["found_by"] = [q]
                seen[e["id"]] = e
            else:
                seen[e["id"]]["found_by"].append(q)
        print(f"      {len(entries)} returned, {kept} in window", file=sys.stderr)
        counts.append((q, len(entries), kept))
        if i < len(queries):
            time.sleep(RATE_SLEEP)

    papers = sorted(seen.values(), key=lambda p: p["published"], reverse=True)
    searched_on = date.today().isoformat()
    write_markdown(args.out, papers, counts, since, until, searched_on)
    print(f"\n{len(queries)} queries → {len(papers)} distinct papers → {args.out}",
          file=sys.stderr)

    if args.json_out:
        with open(args.json_out, "w", encoding="utf-8") as fh:
            json.dump(
                {
                    "searched_on": searched_on,
                    "window": {"since": args.since, "until": args.until},
                    "queries": [{"query": q, "returned": t, "in_window": k}
                                for q, t, k in counts],
                    "papers": papers,
                },
                fh,
                indent=2,
            )
        print(f"JSON → {args.json_out}", file=sys.stderr)

    zeros = [q for q, t, _ in counts if t == 0]
    if zeros:
        print(f"\n⚠️  {len(zeros)} queries returned nothing at all. Likely wrong "
              f"vocabulary rather than an empty area:", file=sys.stderr)
        for q in zeros:
            print(f"    {q}", file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Per-question retrieval baseline on the real datasheets, with a coarse failure category.

    python -m tablerag.bench.real_report --methods naive markdown ours --out results

A question is a retrieval success when a chunk from the right page holding the gold numbers sits inside
the first 2000 retrieved characters. Failures are split into:
  ingestion  no chunk of that page holds the gold numbers at all (table lost, cells merged, units split)
  ranking    such a chunk exists but BM25 does not put it in the first 2000 characters
Finer causes (header loss, stitching, units) need a reader run and a look at the answers; see results/real_baseline.md.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from tablerag.bench.metrics import chars_until, real_evidence
from tablerag.bench.run import cached_ingest
from tablerag.query import normalize_query
from tablerag.retrieve import BM25


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--methods", nargs="+", default=["naive", "markdown", "ours"])
    p.add_argument("--real", type=Path, default=Path("data/real"))
    p.add_argument("--cache", type=Path, default=Path(".cache/real"))
    p.add_argument("--out", type=Path, default=Path("results"))
    args = p.parse_args(argv)

    pdfs = sorted((args.real / "pdfs").glob("*.pdf"))
    qs = [json.loads(x) for x in (args.real / "questions.jsonl").read_text().splitlines() if x]
    qs = [q for q in qs if q.get("verified")]
    rows, summary = [], {}
    for m in args.methods:
        chunks = [c for pdf in pdfs for c in cached_ingest(m, pdf, args.cache).chunks]
        bm25 = BM25(chunks)
        cats: Counter[str] = Counter()
        for q in qs:
            hits = [c for c, _ in bm25.search(normalize_query(q["question"]), 60, q["doc_id"])]
            cost = chars_until(hits, lambda c, q=q: real_evidence(c, q))
            ok = cost is not None and cost <= 2000
            cat = "found" if ok else ("ranking" if any(real_evidence(c, q) for c in chunks) else "ingestion")
            cats[cat] += 1
            rows.append(
                {"method": m, "id": q["id"], "type": q["type"], "doc_id": q["doc_id"], "chars": cost, "result": cat}
            )
        summary[m] = cats
    args.out.mkdir(exist_ok=True)
    (args.out / "real_baseline.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    n = len(qs)
    lines = ["| Method | Found in 2000 chars | Ranking miss | Ingestion miss |", "| --- | ---: | ---: | ---: |"]
    for m, c in summary.items():
        lines.append(f"| {m} | {c['found']}/{n} | {c['ranking']} | {c['ingestion']} |")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

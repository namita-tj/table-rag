# Issue #16: real-PDF ingestion fixes (retrieval only, BM25)

| Method | 1000 | 2000 | 4000 | Median chars |
| --- | ---: | ---: | ---: | ---: |
| Fixed-size text chunks | 70% | 86% | 94% | 600 |
| Ours before | 60% | 72% | 82% | 714 |
| Ours after | 72% | 88% | 96% | 478 |

Exact structured path on the real set: 6 of 50 questions taken, 0 correct before; 0 taken after (everything goes to the reader).
SpecQA (synthetic): retrieval @2000 92.1% to 92.7%, exact path 192/192 correct, unchanged.

What was wrong and what changed:

1. Text below a table was ordered before it (text was cut at table tops, not bottoms), so a table got the next section's heading
   ("6.2 ESD Ratings" on the absolute-maximum table). Text now sits in the gaps between tables (`pdf.py`).
2. Blank label cells (merged cells) left the row without its label ("EN" without "Input voltage"). Text labels are carried down from the row above.
3. The exact path now skips tables whose columns were not recovered ("Column 3", or "-0.3 30" in one cell) and
   no longer treats "maximum voltage on the BOOT pin" as a scan of an unrelated column.
4. The benchmark ingest cache key now includes the source code, so stale pickles are not reused.

Not changed: comparison questions (0% for every method) look like a reader limit; the 7B reader needs a run on JJ's laptop.
Re-run the reader (delete `.cache/real` first, or just run: the key changed):

    py -3.12 -m tablerag.bench.run --suite real --methods naive markdown ours --reader ollama:qwen2.5:7b --cache .cache/real --out results/real-ollama-fixed

# Real datasheets, BM25 + ollama:qwen2.5:7b (issue #15)

4 PDFs (TI LM358, TI TPS54331, ST L78, ST STM32F103), 50 hand-checked questions, reader sees 2000 retrieved characters.
Reproduce:

    py -3.12 -m tablerag.bench.run --suite real --methods naive markdown ours --reader ollama:qwen2.5:7b --cache .cache/real --out results/real-ollama

Retrieval (right page, all gold numbers inside the first N characters):

| Method | 1000 | 2000 | 4000 | Median chars |
| --- | ---: | ---: | ---: | ---: |
| Fixed-size text chunks | 68% | 86% | 94% | 600 |
| Per-page markdown tables | 52% | 68% | 78% | 1000 |
| Ours | 58% | 70% | 80% | 558 |

Answers:

| Method | Correct | Wrong | Refused | Precision when answered |
| --- | ---: | ---: | ---: | ---: |
| Fixed-size text chunks | 62% | 36% | 2% | 63.3% |
| Per-page markdown tables | 54% | 36% | 10% | 60.0% |
| Ours without checkable calculations | 50% | 42% | 8% | 54.3% |
| Ours without verification | 50% | 44% | 6% | 53.2% |
| Ours, ingestion only (plain reader) | 58% | 34% | 8% | 63.0% |
| Ours, full (rows + exact ops + verification) | 50% | 42% | 8% | 54.3% |

Correct by question type (comparison / range / single_cell):

| Method | comparison | range | single_cell |
| --- | ---: | ---: | ---: |
| Fixed-size text chunks | 0% | 80% | 62.2% |
| Per-page markdown tables | 0% | 70% | 54.1% |
| Ours, ingestion only | 0% | 70% | 59.5% |
| Ours, full | 0% | 70% | 48.6% |

## Where "ours" loses

1. **Retrieval on borderless tables.** Ours finds 70% vs 86% for naive at 2000 characters. Per-question rows (`results/real_baseline.jsonl`) put the misses in TPS54331 (7 of 12 questions) and LM358 (5 of 14). Ingestion misses are 0, so the numbers are extracted; the row chunk just ranks badly under BM25. In these tables the label sits on a separate line from its values, so a row chunk has the numbers but not the words the question uses (parameter name, test condition). 3704 chunks against 649 for naive also means many near-identical short rows compete for the same top slots. Naive chunks keep the surrounding prose and headings, which is what BM25 matches on.
2. **0% on comparison questions, for every method.** Only 3 questions, so this is weak evidence, but the pattern is clear: naive finds the right page for 2 of the 3, and still scores 0, so retrieval is not the only cause. Comparison needs two values from two places (two parts or two conditions) inside 2000 characters and one correct judgement; a 7B reader misses it even when both are present. This points at the reader and the question set, not at table parsing.
3. **Why verification and exact ops do not help.** Ingestion alone scores 58%; adding exact ops and verification drops it to 50%, and removing either one leaves it at 50%. So the loss comes from the exact path, not from verification. The structured path took 6 of 50 questions in the retrieval-only run and got none right. It trusts a parsed table cell, and on borderless tables the parsed cell is the wrong column (min/typ/max) or the wrong row, so it answers confidently and wrongly. Verification checks the answer against the same retrieved text, so a wrong cell that is in that text passes. Precision when answered falls from 63% to 54%, which is consistent with that.
4. **Reader noise is large.** 7B local reader, 50 questions: one question is 2 points, so differences under about 6 points between rows are not reliable.

## Next (not in this PR)

- #16: switch the exact path off or restrict it to tables with detected headers; re-run to confirm ours-full climbs back to the ingestion-only 58%.
- Try a hybrid: keep prose chunks next to row chunks, so BM25 sees both labels and values.
- Re-run with a stronger reader (Groq llama-3.3-70b) to separate reader errors from retrieval errors; add more comparison questions.

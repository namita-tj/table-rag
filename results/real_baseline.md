# Real-datasheet baseline (issue #15), retrieval only

50 hand-checked questions over 4 vendor datasheets (TI LM358, TI TPS54331, ST L78, ST STM32F103), BM25, no reader.
Reproduce: `python data/real/fetch.py` then `python -m tablerag.bench.real_report` (per-question rows in `real_baseline.jsonl`).

A question counts as found when a chunk from the right page that holds all gold numbers is inside the first 2000 retrieved characters.

| Method | Found in 2000 chars | Ranking miss | Ingestion miss |
| --- | ---: | ---: | ---: |
| Fixed-size text chunks (naive) | 43/50 (86%) | 7 | 0 |
| Per-page markdown tables | 35/50 (70%) | 15 | 0 |
| Ours (structure-aware rows) | 36/50 (72%) | 14 | 0 |

Failure categories: *ranking* = a chunk with the numbers exists but BM25 puts it past 2000 characters; *ingestion* = no chunk of that page holds the numbers.
Ingestion misses are 0 for every method, so the table text is extracted; the losses are in retrieval.

What this says, honestly:

- On real PDFs our method is **not** ahead of naive chunking here (72% vs 86%), unlike on SpecQA. Its misses are concentrated in `tps54331` (7) and `lm358` (5): borderless tables where one row's label sits on a separate line from its values.
- The exact structured path took 6 of 50 questions and got **0 right**. On this data it should be switched off or tightened until it is understood.
- The metric is lenient: it cannot see a right number in the wrong column (min/typ/max, wrong variant). Wrong-column and units errors only show up with a reader. That run is not done yet.

Not yet run: reader accuracy and the finer categories (header loss, merged cells, units, stitching). Command for the reader run, free hosted model:

    $env:GROQ_API_KEY = "..."
    py -3.12 -m tablerag.bench.run --suite real --methods naive markdown ours --reader groq:llama-3.3-70b-versatile --cache .cache/real --out results/real

Second pass on your NVIDIA GPU with local Ollama (answers cached per model, parsed PDFs reused):

    ollama pull qwen2.5:7b
    py -3.12 -m tablerag.bench.run --suite real --methods naive markdown ours --reader ollama:qwen2.5:7b --cache .cache/real --out results/real-ollama

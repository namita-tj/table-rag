# Table RAG benchmark

Retriever: bm25, reader: ollama:qwen2.5:7b, the reader sees 2000 characters of retrieved text.

## Real datasheets (TI, ST; hand-checked questions)

**Retrieval: is a chunk from the right page that holds the answer numbers within the first N characters retrieved?**

| Method | 1000 chars | 2000 chars | 4000 chars | Median chars needed |
| --- | ---: | ---: | ---: | ---: |
| Fixed-size text chunks (LangChain style) | 68.0% | 86.0% | 94.0% | 600 |
| Per-page markdown tables (pdfplumber) | 52.0% | 68.0% | 76.0% | 1000 |
| Ours: structure-aware rows + exact ops + verification | 72.0% | 88.0% | 96.0% | 463 |

**Answers**

| Method | Correct | Wrong | Refused | Precision when answered |
| --- | ---: | ---: | ---: | ---: |
| Fixed-size text chunks (LangChain style) | 62.0% | 36.0% | 2.0% | 63.3% |
| Per-page markdown tables (pdfplumber) | 48.0% | 32.0% | 20.0% | 60.0% |
| Ours without checkable calculations | 64.0% | 30.0% | 6.0% | 68.1% |
| Ours without verification | 64.0% | 32.0% | 4.0% | 66.7% |
| Ours: ingestion only (plain reader) | 64.0% | 32.0% | 4.0% | 66.7% |
| Ours: structure-aware rows + exact ops + verification | 64.0% | 32.0% | 4.0% | 66.7% |

Correct answers by question type:

| Method | comparison | range | single_cell |
| --- | ---: | ---: | ---: |
| Fixed-size text chunks (LangChain style) | 0.0% | 80.0% | 62.2% |
| Per-page markdown tables (pdfplumber) | 0.0% | 60.0% | 48.6% |
| Ours without checkable calculations | 0.0% | 70.0% | 67.6% |
| Ours without verification | 0.0% | 70.0% | 67.6% |
| Ours: ingestion only (plain reader) | 0.0% | 70.0% | 67.6% |
| Ours: structure-aware rows + exact ops + verification | 0.0% | 70.0% | 67.6% |

# Table RAG benchmark

Retriever: bm25, reader: none (retrieval only), the reader sees 2000 characters of retrieved text.

## SpecQA (synthetic datasheets, exact answers)

**Ingestion: does each table row survive in one chunk?**

| Method | Rows intact | Rows intact + section named | Chunks | Mean chunk chars | Sec/page |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed-size text chunks (LangChain style) | 100.0% | 66.9% | 89 | 721.7 | 0.0094 |
| Per-page markdown tables (pdfplumber) | 100.0% | 0.0% | 532 | 113.9 | 0.0141 |
| Camelot tables + text chunks | 100.0% | 0.0% | 203 | 271.9 | 0.2849 |
| Ours: structure-aware rows + exact ops + verification | 100.0% | 100.0% | 795 | 263.4 | 0.0142 |
| Ours without row context | 100.0% | 0.0% | 795 | 194.4 | 0.0135 |
| Ours without cross-page stitching | 100.0% | 100.0% | 890 | 255.9 | 0.0155 |
| Ours without table and profile chunks | 100.0% | 100.0% | 619 | 228.0 | 0.0141 |

**Retrieval: is the chunk holding the evidence row within the first N characters retrieved?**

| Method | 1000 chars | 2000 chars | 4000 chars | Median chars needed | 2000 chars, cross-page rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed-size text chunks (LangChain style) | 65.3% | 69.7% | 74.8% | 795 | 23.8% |
| Per-page markdown tables (pdfplumber) | 18.9% | 51.1% | 95.6% | 1980 | 68.3% |
| Camelot tables + text chunks | 3.2% | 18.6% | 83.6% | 2893 | 23.8% |
| Ours: structure-aware rows + exact ops + verification | 76.7% | 92.7% | 100.0% | 411 | 88.1% |
| Ours without row context | 0.3% | 19.6% | 62.1% | 3092 | 28.6% |
| Ours without cross-page stitching | 71.3% | 90.2% | 100.0% | 442 | 90.5% |
| Ours without table and profile chunks | 75.4% | 93.1% | 100.0% | 398 | 88.1% |

Exact structured path (no language model): took 192 of 445 questions, 192 correct (100.0%).


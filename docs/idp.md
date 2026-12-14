# Intelligent document processing

Table-RAG can be used as the extraction and verification core of an IDP pipeline. The
implementation exposes stable table records, exact evidence, field validation and
confidence-based human review.

## Supported processing stages

- Digital and ruled PDF tables
- OCR fallback for scanned pages when OCR dependencies are installed
- Borderless-table and headerless-table fallback extraction
- Multi-level-header normalization
- Merged-cell placeholder preservation
- Per-cell source page and confidence metadata
- Required-field and regular-expression validation
- Low-confidence routing to human review
- Exact calculation verification before an answer is accepted

## Validation example

```python
from tablerag.idp import ExtractionEvidence, validate_document

row = {
    "invoice_id": ExtractionEvidence("INV-1042", 3, 0.98),
    "amount": ExtractionEvidence("1250.00", 3, 0.91),
}
validation, review = validate_document(
    [row],
    required=("invoice_id", "amount"),
    patterns={"invoice_id": r"INV-\d+"},
)
```

## Deployment architecture

1. Ingest: PDF/OCR, table detection and header normalization
2. Transform: table-to-row records, typed fields and validation
3. Retrieve: existing exact/BM25/dense retrieval
4. Verify: source checks and calculation checks
5. Review: route low-confidence or failed-validation records to a UI
6. Orchestrate: expose the API through FastAPI or a workflow engine

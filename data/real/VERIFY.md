# Verifying questions.draft.jsonl (issue #14)

All 50 questions were drafted from the PDF text layer and are `"verified": false`.
Nothing here is ground truth until a human has checked it against the rendered page.

1. `python data/real/fetch.py` (hash mismatch = new revision, page numbers may shift).
2. For each line: open `pdfs/<doc_id>.pdf` at `page`, find `table_id`, find the row in `expected_row`.
3. Check `answer` against the page as you see it (units, min/typ/max column, correct variant column).
4. Fix `answer` / `page` / `expected_row` if wrong, set `"verified": true`. Delete the question if it is ambiguous.
5. Check the page number is the PDF page index (equals the printed number in all four files).

About 1 minute per question, so 50 to 60 minutes. Look hardest at the TI tables (borderless, merged
variant cells) and at STM32 Table 16 (multi-column conditions); the column reading is where drafts go wrong.

`expected_row` is the row label (and column, after `|`) the citation should point to, for scoring citation accuracy.
`type` is one of single_cell, range, comparison. Multi-page coverage is thin (1 question, LM358 IQ row on p.7);
add more while verifying if you spot a table that spans pages.

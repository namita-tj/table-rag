"""Ingestion on synthetic datasheets: tables must come back complete, in context and on the right page."""

from tablerag.ingest.baselines import ingest_markdown, ingest_naive
from tablerag.ingest.common import split_text, to_markdown
from tablerag.ingest.structured import derived_fields, heading_in, ingest_structured


def _main_tables(result):
    return [t for t in result.tables if t.title.endswith("Operating points")]


def _check_sheet(path, sections):
    result = ingest_structured(path)
    tables = _main_tables(result)
    assert len(tables) == len(sections)  # stitched: one table per model, not one per page
    for t, sec in zip(tables, sections, strict=True):
        assert t.context == f"{sec.number} {sec.code} - {sec.name}"
        assert [r.label for r in t.rows] == [s.name for s in sec.stages]
        assert [r.page for r in t.rows] == sec.stage_pages
        assert t.pages == sorted(set(sec.stage_pages))
    return result


def test_structured_restores_every_row_with_header_context_and_page(datasheet):
    path, sections = datasheet
    result = _check_sheet(path, sections)
    t = _main_tables(result)[0]
    s = sections[0].stages[0]
    assert t.rows[0].cells == {
        "Stage": s.name,
        "Speed [rpm]": f"{s.min_rpm} - {s.max_rpm}",
        "Duty": s.duty,
        "Max. pressure [bar]": s.pressure,
    }


def test_structured_handles_continuations_without_a_header(minmax_sheet):
    path, sections = minmax_sheet
    result = _check_sheet(path, sections)
    row = _main_tables(result)[0].rows[-1]  # printed on a page without a header row
    assert set(row.cells) == {
        "Stage",
        "Min. speed [rpm]",
        "Max. speed [rpm]",
        "Continuous",
        "Intermittent",
        "Max. pressure [bar]",
    }


def test_page_furniture_is_removed(datasheet):
    result = ingest_structured(datasheet[0])
    assert not any("Example Industries" in c.text or "Page 3 of" in c.text for c in result.chunks)
    assert not any("Document ID" in h for t in result.tables for h in t.headers)


def test_row_chunks_carry_context_ids_and_exact_values(datasheet):
    result = ingest_structured(datasheet[0])
    row = next(c for c in result.chunks if c.kind == "row")
    assert row.text.startswith("PX product family technical datasheet > 4.1 PX-100 - Compact pump > Table 4.1-1")
    assert f"[{row.row_ids[0]}]" in row.text and "Speed min [rpm]" in row.text
    kinds = {c.kind for c in result.chunks}
    assert {"row", "table", "profile", "text"} <= kinds


def test_ablation_switches(datasheet):
    plain = ingest_structured(datasheet[0], context=False, table_chunks=False, profiles=False)
    assert {c.kind for c in plain.chunks} == {"row", "text"}
    assert not any("PX-100 - Compact" in c.text for c in plain.chunks if c.kind == "row")
    unstitched = ingest_structured(datasheet[0], stitch=False)
    assert len(unstitched.tables) > len(ingest_structured(datasheet[0]).tables)


def test_baselines_produce_chunks_with_pages(datasheet):
    path, sections = datasheet
    for fn in (ingest_naive, ingest_markdown):
        r = fn(path)
        assert r.chunks and all(c.pages for c in r.chunks)
        assert r.pages == sections[-1].stage_pages[-1] + 1  # + the appendix page


def test_helpers():
    assert heading_in("Contents\n4.2 PX-200 - Standard pump\nThe PX-200 may ...") == "4.2 PX-200 - Standard pump"
    assert heading_in("4.1 PX-100 - Compact pump .............. 3") == ""
    assert derived_fields("Speed [rpm]", "900 - 1500") == {"Speed min [rpm]": "900", "Speed max [rpm]": "1500"}
    assert derived_fields("Continuous", "✓") == {"Continuous": "yes"}
    text = "word " * 500
    spans = split_text(text, 100, 20)
    assert all(e - s <= 100 for s, e in spans) and spans[-1][1] == len(text)
    assert to_markdown([["a", "b|c"], ["1", "2"]]).splitlines()[0] == "| a | b\\|c |"


def _pdf_with_tables(path, tables):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle

    story = []
    for data in tables:
        table = Table(data)
        table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black)]))
        story += [table, Spacer(1, 12)]
    SimpleDocTemplate(str(path), pagesize=A4).build(story)
    return path


def test_single_row_table_is_kept_as_data(tmp_path):
    path = _pdf_with_tables(
        tmp_path / "payslip.pdf",
        [[["Description", "Amount"], ["Base salary", "4,000.00"], ["Income tax", "620.00"]], [["Net pay", "3,380.00"]]],
    )
    result = ingest_structured(path)
    lone = next(t for t in result.tables if t.headers == ["Column 1", "Column 2"])
    assert [(r.label, r.cells) for r in lone.rows] == [("Net pay", {"Column 1": "Net pay", "Column 2": "3,380.00"})]
    assert any("Net pay" in c.text and "3,380.00" in c.text for c in result.chunks if c.kind == "row")
    # the ordinary table still uses its first row as the header
    normal = next(t for t in result.tables if t.headers == ["Description", "Amount"])
    assert [r.label for r in normal.rows] == ["Base salary", "Income tax"]


def test_single_row_table_is_retrievable(tmp_path):
    from tablerag.retrieve import BM25

    path = _pdf_with_tables(tmp_path / "slip.pdf", [[["Employee", "Jordan Sample"]], [["Net pay", "3,380.00"]]])
    result = ingest_structured(path)
    assert len(result.tables) == 2
    top, _ = BM25(result.chunks).search("net pay", 1)[0]
    assert "3,380.00" in top.text and "slip:t2:r1" in top.row_ids  # traceable back to the exact row


def test_blank_label_cells_inherit_the_row_above():
    from tablerag.ingest.structured import _fill_spanned

    assert _fill_spanned(["", "EN", "-0.3"], ["Input voltage", "VIN", "-0.3"]) == ["Input voltage", "EN", "-0.3"]
    assert _fill_spanned(["", "x"], ["12", "y"]) == ["", "x"]  # numbers are never carried down


def test_text_below_a_table_comes_after_it(tmp_path):
    from tablerag.pdf import read_page

    class Box:
        bbox = (0, 100, 50, 150)

        def extract(self):
            return [["a", "b"]]

    class Text:
        def crop(self, box):
            self.box = box
            return self

        def extract_text(self):
            return f"text {self.box[1]:.0f}"

    class Page:
        height, width, page_number = 300, 100, 1

        def find_tables(self, table_settings):
            return [Box()]

        def filter(self, fn):
            return Text()

        def extract_words(self, **kw):
            return []

    kinds = [(k, v if k == "text" else "") for k, v in read_page(Page()).blocks]
    assert kinds == [("text", "text 0"), ("table", ""), ("text", "text 150")]

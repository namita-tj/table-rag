from tablerag.answer import ChatReader
from tablerag.bench.metrics import real_correct, real_evidence
from tablerag.types import Chunk


def test_real_correct_ranges_and_signs():
    q = {"answer": "-65 to 150 °C"}
    assert real_correct(q, "Storage temperature is -65 to 150 °C")
    assert not real_correct(q, "150 °C")
    assert real_correct({"answer": "±13 or 26 V"}, "13 or 26")
    assert real_correct({"answer": "P (PDIP), 80.9 °C/W"}, "PDIP: 80.9")
    assert real_correct({"answer": "not specified (—)"}, "Not specified")


def test_real_evidence_needs_page_and_numbers():
    q = {"doc_id": "d", "page": 4, "answer": "35 V"}
    assert real_evidence(Chunk("c", "d", "VI max 35 V", [4]), q)
    assert not real_evidence(Chunk("c", "d", "VI max 35 V", [5]), q)
    assert not real_evidence(Chunk("c", "d", "VI max 40 V", [4]), q)


def test_chat_reader_caches(tmp_path, monkeypatch):
    calls = []
    r = ChatReader("ollama:m", tmp_path, pause=0)
    monkeypatch.setattr(r, "_call", lambda p: calls.append(p) or "42")
    assert r.generate(["a", "a", "b"]) == ["42", "42", "42"]
    assert calls == ["a", "b"]
    again = ChatReader("ollama:m", tmp_path, pause=0)
    monkeypatch.setattr(again, "_call", lambda p: calls.append(p) or "x")
    assert again.generate(["a", "b"]) == ["42", "42"] and len(calls) == 2

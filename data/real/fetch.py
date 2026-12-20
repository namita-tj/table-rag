"""Download the real datasheets listed in SOURCES.md into data/real/pdfs/.

The PDFs are vendor-copyrighted and are not committed. Hashes are for the revisions the
questions were written against; a mismatch means the vendor published a new revision, so
page numbers in questions.draft.jsonl may be off.
"""

import hashlib
import sys
import urllib.request
from pathlib import Path

SOURCES = {
    "lm358": ("https://www.ti.com/lit/ds/symlink/lm358.pdf", "6f3118606d0a0da321221384c1882bf01979fd3da40045f760728b65cdfa842a"),
    "tps54331": ("https://www.ti.com/lit/ds/symlink/tps54331.pdf", "f038dc3e6d1e6ab348fc1fe478f76510a7704f32f73bc6260b7713fbf46a0346"),
    "l78": ("https://www.st.com/resource/en/datasheet/l78.pdf", "ccba643d1b7ced872f7048c58d32edf23cc165febedc984a8592254c47b0ca1a"),
    "stm32f103c8": ("https://www.st.com/resource/en/datasheet/stm32f103c8.pdf", "1e54ce18e6c34c5b4a78986f26e245e143748c721009fc9af5953795c30686bc"),
}


def main() -> int:
    out = Path(__file__).parent / "pdfs"
    out.mkdir(exist_ok=True)
    bad = 0
    for doc_id, (url, sha) in SOURCES.items():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=120).read()
        (out / f"{doc_id}.pdf").write_bytes(data)
        ok = hashlib.sha256(data).hexdigest() == sha
        bad += not ok
        print(f"{doc_id}: {'ok' if ok else 'HASH MISMATCH (new revision?)'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

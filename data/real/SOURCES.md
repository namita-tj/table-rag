# Real datasheets (issue #13)

PDFs are **not committed**: all four are vendor-copyrighted and none of the vendors grants a
redistribution licence. They are public downloads. Run `python data/real/fetch.py` to get them
into `data/real/pdfs/` (SHA-256 pinned to the revision the questions use).

| doc_id | Part | Vendor | Revision | Pages | Table style (to confirm by eye) | URL |
|---|---|---|---|---|---|---|
| lm358 | LM158/258/358/2904 op-amp family | Texas Instruments | SLOS068AB, Oct 2024 | 68 | borderless, merged cells, rows keyed by part-number variant | https://www.ti.com/lit/ds/symlink/lm358.pdf |
| tps54331 | TPS54331 buck converter | Texas Instruments | SLVS839H, Oct 2023 | 41 | borderless, section header rows, footnotes | https://www.ti.com/lit/ds/symlink/tps54331.pdf |
| l78 | L78 positive voltage regulators | STMicroelectronics | DS0422 Rev 38 | 55 | ruled grid, one table per variant | https://www.st.com/resource/en/datasheet/l78.pdf |
| stm32f103c8 | STM32F103x8/xB MCU | STMicroelectronics | DS5319 Rev 20 | 114 | ruled grid, multi-column conditions | https://www.st.com/resource/en/datasheet/stm32f103c8.pdf |

## Licence verdict

Copyright is held by TI and ST respectively. Use as a private benchmark input is fine; copying
the PDFs into this public repo is not clearly allowed, so only the download script, hashes and
hand-written questions (our own work) are committed. Questions quote short values only.
I did not read each vendor's current terms page end to end; JJ should skim TI's and ST's
terms of use once before the repo is promoted.

Page numbers in the questions are PDF page indices (1-based), which equal the printed page
numbers in all four files.

# Text, signs and reconstruction

This is an independent second edition. `../babylon-gilgamesh` retains the
previous Sandars edition. No book has been built for this revision.

The optional [Sandars selection](NK-SANDERS.md) now preserves that translation
against the current George passage divisions. Its extraction and concordance
are separate from the reference corpus; the chapter TeX and commentary retain
George. See `make sanders`, `make translations-check` and `nt/README.md`.

## Current English revision

The authoritative reading English is now in `../corpus.json.gz`. Tablets I–XI
follow `../gilgamesh-andrew-george-pages-34-82.md`: 585 Standard Babylonian
stanzas and 2,339 poetic lines, with repeated page-boundary fragments joined.
Editorial prose, captions and explicitly labelled earlier-version supplements
are excluded. Tablet XII is unchanged because its translation is outside that range.

The 566 current passages retain every existing original sign and commentary.
Uncollated new stanzas share the preceding original span; superseded fragments
are regrouped with the revised passage. Thus current passage numbers are not
always printed stanza numbers. `second-edition-concordance.tsv` maps current
passages, source stanza IDs and previous verse numbers. Raw transcription lines
are retained per record, including its conjectural emphasis; the reading English
uses the existing plain-text convention. Original brackets and lacunae remain.

The earlier Tablet IV ending is now placed within Tablet V. Cuneiform was moved
with those passages, not newly reconstructed. Historical collation notes are
labelled as such; independent collation of added English remains outstanding.
Normalize the reviewed corpus to retain these changes. The original PDF importer
still reads the frozen earlier extraction described below and would revert them.

## Historical English import and divisions

`george-gilgamesh.pdf` is a byte-for-byte copy of the supplied root
`gilgamesh.pdf`: Andrew George's Penguin translation. The concordance records
its SHA-256 and import rejects a changed PDF.

The reading text consists of Standard Babylonian verses on PDF pages 62–160
(printed pages 1–99), followed by the Akkadian Tablet XII appendix on PDF pages
252–256 (printed pages 191–195). The appendix is physically inside the later
Sumerian section of the PDF; only its explicitly introduced Akkadian translation
is included. The long introduction, chapter summaries, illustrations, captions,
separate Sumerian poems, and explicitly labelled Old/Middle Babylonian and
Hittite insertions are excluded.

`george-stanzas.json.gz` was the original English and source concordance:
580 verse blocks, 19,825 English words, twelve tablets. Printed stanza spaces
and section breaks determine the blocks. Eight continuations across page turns
remain in the same verse; indentation used to wrap a long line is unwrapped.
There is no target word count and import never changes the divisions.

Each stanza retains its source page, bounding coordinates, raw OCR lines and
margin labels. `george-standard.xml.gz` and `george-appendix.xml.gz` retain
Poppler's source positions. A second Tesseract pass was compared with the PDF's
embedded OCR. `extraction-review.json.gz` records exclusions, corrections,
page continuations, the recovered Standard Babylonian bread/ale stanza, and
two unmatched printed brackets repaired without changing any words.

## Cuneiform

The Great Library Project data was captured locally as Library of Erech JSON.
`erech/p000.json.gz` through `erech/p028.json.gz` retain the same JSON content
as the build inputs in `../src/0-library-of-erech/`. The original We The
Nameless import and reader are recorded in the [repo provenance](../../../../PROVENANCE.md).

`lineStarts` and `lineLabels` locate the words on each source line. For a
chosen spelling, `wc.ms` identifies the witness and `wc.cun` records each
sign's preservation code. The capture uses `o` for preserved, `d` for
damaged, and `b` for broken or restored. Alternate witness spellings are in
`spell`. Each sign token also flags whether it is a determinative, which
the edition displays as a sign without adding a pronounced syllable.

`signs.json.gz` retains the earlier edition's complete eBL line, manuscript
and aligned-word projection, including the Babylonian spelling parallels.
Its Sandars-only display table has been removed from this copy. The raw
`ebl-*.json.gz` and `old-babylonian-*.json.gz` captures retain the editions'
credits, manuscript metadata and readings. The source is the
[electronic Babylonian Library Gilgamesh edition](https://www.ebl.lmu.de/corpus/L/1/4).
The cuneiform reading text follows the Standard Babylonian line identities;
an older spelling used to supply a lost word is identified as a parallel and
printed pale.

Some passages formerly numbered under Tablet IV now belong to Tablet V.
The concordance preserves the PDF's order and names the current source lines.
For example, the bellowing at PDF IV 208–209 uses current SB V 103–104. A
physical source line is printed once even when its translation occupies more
than one English poetic line.

`george-sign-values.json.gz` extends the retained encoding dictionary with
unambiguous mappings from the [ORACC Sign List](https://github.com/oracc/osl/blob/master/00lib/osl.asl).
The captured `osl.asl.gz` declares CC0. Additional number spellings retain
their composition evidence. An absent Unicode mapping is repaired as an
encoding issue; it is not treated as evidence that the clay was broken.

## What pale signs mean

| Display | TeX | Gray | Evidence |
| --- | --- | --- | --- |
| Black | `\sv` | 0.00 | A preserved sign in the chosen spelling. |
| Gray | `\sd` | 0.35 | A partially damaged sign or uncertain source reading. |
| Palest gray | `\sr` | 0.78 | A restored sign, a supplied parallel spelling, or an editorial syllabic spelling. |

These colors describe preservation and editorial supply, not measured
probabilities. The EPUB styles use the same values in color and monochrome.

For a reconstructed word without a chosen spelling, import first searches
identified eBL and Erech spellings of that form, allowing their vowel and
`h`/`ḫ` conventions. All signs borrowed into the gap remain pale, including
signs preserved perfectly in the parallel. Each occurrence records both the
target line and the spelling's source. There are 1,802 such supplied words.

Sixty-one forms, occurring 65 times, have no usable parallel spelling in the frozen
data. Their explicit syllabic decisions are in `inferred-spellings.json.gz`.
These spellings express an already reconstructed Akkadian word. They do not
establish that an ancient scribe used that orthography. The corpus identifies
them as `editorial-syllabic-spelling` and prints every supplied sign pale.
Two bracketed speech/catchline formulas in the PDF are also explicitly supplied
from recurring vocabulary; their entire cuneiform is pale.

An untranslated lacuna provides no word to spell. Its raw unread signs remain
in the source capture; no replacement word is invented for the reading column.
The English retains the PDF's gaps. The displayed cuneiform contains only
Unicode cuneiform signs and word spaces, with no `x`, ellipsis or gap notice
masquerading as a sign.

## Historical editorial limit (before the English revision)

Twelve passages use older English readings that differ from the newer Akkadian
reconstruction. They are identified in [the editorial review](../EDITORIAL-REVIEW.md),
the corpus's `publication_review`, and the affected verses' commentary. In
particular, the current reconstruction cannot verify the PDF's two defiant
speech lines after Gilgamesh laughs at Enkidu. Removing `x` does not establish
that these are exact bilingual counterparts. Collation with the older critical
score remains necessary before that claim can be made.

The older scores were located in SOAS's repository, but their pages returned
HTTP 403 during retrieval. No inaccessible score has been claimed as evidence.
The raw PDF, the newer reconstruction and the disagreements are all retained.
The candidate resources are George's [2003 critical edition](https://soas-repository.worktribe.com/output/446254),
the [Tablet II score](https://soas-repository.worktribe.com/output/452125),
the [Tablet III score](https://soas-repository.worktribe.com/output/452121), and
the [Tablet V score](https://soas-repository.worktribe.com/output/452113).

The first edition's four authored comments are saved in
`previous-commentary.json.gz`. “Gilgamesh was hot.” remains beside the
creation passage. Comments tied to Sandars-only divine attributions stay in the
archive and in the untouched first edition.

## Reproduce and check

From `logos/`, these commands only import or validate text:

```sh
python3 bin/logos.py import gilgamesh2
make gilgamesh2-validate
python3 -m unittest discover -s bin/tests -p 'test_gilgamesh2.py' -v
```

Imports read frozen local data and preserve the editable commentary. They do
not fetch sources, run an alignment model, compile TeX or build an EPUB.
The regression checks cover the PDF concordance, page continuations, source
identities, absence of placeholders, per-sign preservation, restoration
evidence, bundled-font coverage and both EPUB gray styles using a synthetic
in-memory fixture.

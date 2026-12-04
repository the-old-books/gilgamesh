# Selectable English

`andrew-george/01.md` through `12.md` retain the reference English, byte for
byte, from the former `01-gilgamesh/` directory. The existing
`tex/01-gilgamesh/*.tex` files retain their George English, original column and
editable commentary. Ordinary builds use those poetic lines directly.

`nk-sanders/` uses the same 566 references. The spelling of this directory and
the PDF filename follows the requested interface; the translator's name in
credits is N. K. Sandars.

```sh
make sanders                   # build/nk-sanders/master.pdf
make sanders-bw                # build/nk-sanders-bw/master.pdf
make logos                     # build and open build/logos-demos/master.pdf
make TRANSLATION=nk-sanders build-pdf
make translations-check        # text checks, including fresh PDF extraction
make translations-test         # regression checks; synthetic fixtures only
make translations-review       # build/translation-concordance.tsv
```

The shared EPUB, print and suite commands continue to publish George. A
non-George `TRANSLATION` on those commands stops with an explanation; it cannot
silently publish the wrong English. The new selection targets produce reading
PDFs. Each translation and monochrome variant has its own default build folder.
The prepared Lua contents also change when a caller reuses a custom `BUILD`
folder with another selection.

## Rows and omissions

Every chapter file contains tab-separated rows:

```text
Gilgamesh 01:13<TAB>When the gods created Gilgamesh they gave him a perfect body.
Gilgamesh 01:13a<TAB>Shamash the glorious sun endowed him with beauty, ...
Gilgamesh 01:14<TAB>
```

`<TAB>` above means a literal tab. An empty row explicitly records absent
English. It prints an empty left column while the original and commentary
remain at their reference number. A missing row is an error; there is no
fallback to George or a nearby Sanders passage.

Letters identify insertions after their numeric anchor. `0a` precedes a
chapter's first reference verse. Insertions have an empty original column and
no authored commentary. They do not advance the reference counter. Small
medium-grey notes identify known source traditions; unknown provenance is
left unclaimed. `alignment.tsv` records omissions, additions, adaptations,
reordering, source character ranges and provenance without printing gap labels
in the book.

The LuaLaTeX hook replaces only the English argument when the alternate
translation is selected. It forwards the other two arguments unchanged.
Prepared data contain all reference keys, including empty ones, and reject
unknown keys. Measurement and printing can look up the same English repeatedly
without consuming any text.

## Maintaining the concordance

The PDF extraction and explicit spans in `sources/nk-sanders-*.json` are the
authority for Sanders rows. Review a boundary change there, then run
`make translations-refresh` and `make translations-check`. Editing a derived
row alone causes validation to stop. Commentary edits in the chapter TeX are
accepted without changing the concordance. Changes to reference English,
original spans or verse divisions require a reviewed concordance update.

Use this directory's `make normalize` to regenerate the reference edition.
It runs the existing shared normalizer, moves its English output back to
`nt/andrew-george/`, updates the shared generated-file checksums, then checks
both translations. A direct invocation of the parent normalizer still knows
the old book-shaped `nt/01-gilgamesh/` layout; after such an invocation, run
`python3 bin/translations.py migrate` before checking translations. Migration
refuses conflicting George text.

Another translation can use a named directory with the same complete numeric
row set, explicit empty rows, optional anchored lettered rows, and
`metadata.json` containing plain-text `credit` and `scope` strings. Selecting
`TRANSLATION=<directory-name>` prepares its lookup table without rewriting
chapter TeX. The source-span conservation checks are specific to the reviewed
Sanders import; a new translation needs its own source review.

## Logos Demos

[`logos-demos/`](logos-demos/) began as a copy of `andrew-george/`. Every
passage was reviewed against George and the corresponding Sandars passage or
sequence, and the English was rewritten passage by passage. It is a literary
adaptation of supplied English texts, credited to Logos Demos. It does not
claim a fresh translation from Akkadian,
new manuscript research, or authorship by either source translator. The
reference is the second-edition transcription already in this repository.

The text keeps all 566 numbered passages, in order, with no lettered
insertions or empty English rows. It keeps the reference’s 2,339 lines in
Tablets I–XI and 153 lines in the Tablet XII appendix. A literal ` | ` separates
poetic lines within each tab-separated row. The `line_separator` in
`metadata.json` tells the existing PDF selection code to print each segment
as an individual line. It is not printed as a bar. `make translations-check`
rejects a lost, added, empty or reordered passage and a changed line count.

George controls the events, speakers, names, measurements, repeated speeches,
recoveries and visible gaps. Sandars supplies phrasing wherever it expresses
that same meaning naturally. Her concrete language, direct storytelling,
ceremonial parallelism and intimacy in grief guide passages she did not have.
The comparison is semantic: a phrase assigned to a neighbouring Sandars row
can belong to the passage being adapted. A matching row number alone does not
make the two texts equivalent.

In particular:

- The two dream accounts, the five dreams on the forest journey, and the
  three tellings of Gilgamesh’s grief remain repeated. Recurring English
  phrases let those repetitions sound like refrains.
- The recovered forest includes its birds, insects and monkeys, Humbaba’s
  pleas, and Enkidu’s question about the wasteland they have made. These are
  adapted from George where Sandars has no counterpart.
- George’s readings prevail where the versions differ: the hoopoe, the
  gardener changed to a dwarf, thirteen winds, three hundred poles, Nimush,
  and the Plant of Heartbeat. The tale’s facts do not change to accommodate
  an attractive phrase.
- Square brackets identify wording adapted from George’s restorations;
  ellipses retain unresolved gaps. The broken funeral-gift inventory remains
  broken. These marks describe the English reference’s evidence, not a new
  sign-by-sign collation of the original column.
- Sandars’s additional material from other traditions is not inserted. Her
  famous advice to enjoy ordinary life therefore remains outside this
  edition’s Tablet X. Tablet XII, for which this Sandars version has no
  counterpart, is adapted throughout from George and remains an appendix.
- The return to Uruk repeats the opening’s language about the wall, its
  brickwork and its dimensions.

Edit these rows directly; `translations-refresh` regenerates the reviewed
Sandars import only. The existing cuneiform, commentary and George edition
remain in their own authoritative files. `make logos` uses the existing
reading-PDF path, builds into `build/logos-demos/`, and opens the PDF after a
successful build. The shared publication commands continue to use George.

Text checks, Lua preparation, a dry run of `make logos`, and the synthetic
selection-hook tests can all run without building the book. Mechanical
validation establishes structure and rendering behaviour; literary quality
and interpretation remain editorial judgements.

# Gilgamesh

Run `make` to open the outlined interlinear edition with Andrew George’s
translation, the reading guide, and the authored commentary. The outline is
generated in `runtime/gilgamesh-vectorized.pdf` from the reading PDF.
`make build` stages the checked-in reading PDF in `build/gilgamesh.pdf`, and
`make rebuild-gilgamesh` typesets it from the editable sources. Run `make check`
to validate the verse data.

Run `make publish` (also `make gilgamesh-publish`) to refresh the outlined
reading PDF and checked EPUB in `runtime/` and the outlined paperback interior
and wrap in `pub/kdp/`. Set `PUBLISH_EBOOK=0` to skip the EPUB, or run
`make gilgamesh-ebook` for the EPUB alone.

`make publish-kdp` builds just the print pair. It typesets the no-bleed interior
without the reading PDF's full-page front cover. `COVER_INTERIOR=path/to/interior.pdf`
packages an existing outlined print interior.
`make cover COVER_INTERIOR=path/to/interior.pdf` builds a standalone wrap in
`build/`, with an optional `COVER_OUTPUT` path. The spine uses the interior's
page count rounded up to an even number. Select `KDP_PAPER=white`, `cream`,
`standard-color`, or `premium-color` (the default) to match the KDP stock.

The print build uses LuaLaTeX, Python 3, Ghostscript, qpdf and Poppler. EPUB
generation uses Pandoc and EPUBCheck.

The reading layout gives each passage its own reference and prints the third TeX
argument as commentary where present. Source and edition notes live alongside
the editable texts. [Provenance](PROVENANCE.md)

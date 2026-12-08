# Gilgamesh

Run `make` to open the lead book or `make help` to list titles. Run `make check`
to validate the verse data. `make rebuild-BOOK` typesets the editable sources
into `build/`, and `make build` stages the checked-in PDFs in `editions/`.
The reading PDF opens with the series cover and a plate on cuneiform. [Script-history sources](SCRIPT-HISTORY.md) The cuneiform reading guide is kept with the source.

Run `make gilgamesh-publish` to build an outlined print PDF and a checked
EPUB from the editable sources in `runtime/`. Set `PUBLISH_EBOOK=0` for the
PDF alone, or run `make gilgamesh-ebook` for the EPUB alone. Print outlining
needs Ghostscript, qpdf and Poppler. EPUB generation needs Pandoc and EPUBCheck.

The reading layout gives each passage its own reference and leaves the third TeX
argument available for future commentary. Source and edition notes live alongside
the editable texts. [Provenance](PROVENANCE.md)

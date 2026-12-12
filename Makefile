.DEFAULT_GOAL := open

BOOKS := gilgamesh
PREFIX ?= $(HOME)/.global
ROOT_OPEN ?= xdg-open
PYTHON ?= python3
LATEX ?= lualatex
DEST := $(DESTDIR)$(PREFIX)/share/doc/old-books/gilgamesh
PDFS := $(addprefix build/,$(addsuffix .pdf,$(BOOKS)))
REBUILDS := $(addprefix rebuild-,$(BOOKS))
VECTOR_PDF := runtime/gilgamesh-vectorized.pdf

PUBLISH_EBOOK ?= 1
BOOK_RELEASE_FALLBACK := src/logos-demos/bin/book-release
BOOK_RELEASE ?= $(or $(firstword $(wildcard $(ROOT)/src/thedynamiclinker/logos-demos/bin/book-release ../../thedynamiclinker/logos-demos/bin/book-release)),$(BOOK_RELEASE_FALLBACK))
KDP_PAPER ?= premium-color
KDP_OUTPUT_DIR ?= pub/kdp
COVER_INTERIOR ?=
COVER_OUTPUT ?= build/gilgamesh-cover-vectorized.pdf
KDP_SOURCE := source/gilgamesh/gilgamesh/build/kdp-interior/master.pdf
KDP_COVER := $(PYTHON) source/gilgamesh/gilgamesh/bin/kdp-cover.py --paper "$(KDP_PAPER)" --latex "$(LATEX)"

.PHONY: help open open-pdf pdf build rebuild install develop uninstall clean check $(BOOKS) $(REBUILDS) publish gilgamesh-publish publish-kdp kdp-interior cover gilgamesh-ebook book-release-tool
help:
	@printf '%s\n' 'Books: $(BOOKS)' \
	    'make BOOK opens its outlined PDF; make rebuild-BOOK typesets the editable sources.' \
	    'make publish (gilgamesh-publish) refreshes runtime/ releases and the pub/kdp/ print pair.' \
	    'make publish-kdp builds just the print pair. Choose KDP_PAPER to match the selected KDP stock.' \
	    'make cover builds just the wrap. Set COVER_INTERIOR and COVER_OUTPUT to use specific paths.' \
	    'make gilgamesh-ebook builds EPUB only. Use PUBLISH_EBOOK=0 to skip EPUB when publishing.' \
	    'make build | check | install | develop | uninstall | clean'

pdf open open-pdf: gilgamesh

gilgamesh: $(VECTOR_PDF)
	"$(ROOT_OPEN)" "$<"

build: $(PDFS)

build/%.pdf: editions/%.pdf
	install -D -m 644 "$<" "$@"

$(VECTOR_PDF): build/gilgamesh.pdf | book-release-tool
	"$(BOOK_RELEASE)" vectorize "$<" "$@"

rebuild: $(REBUILDS)

rebuild-gilgamesh:
	$(MAKE) -C source/gilgamesh/gilgamesh build-pdf
	install -D -m 644 source/gilgamesh/gilgamesh/build/master.pdf build/gilgamesh.pdf

kdp-interior:
	$(MAKE) -C source/gilgamesh/gilgamesh BUILD=build/kdp-interior INCLUDE_COVER=0 build-pdf

cover: $(if $(strip $(COVER_INTERIOR)),,kdp-interior)
	$(KDP_COVER) "$(or $(COVER_INTERIOR),$(KDP_SOURCE))" "$(COVER_OUTPUT)"

publish-kdp: $(if $(strip $(COVER_INTERIOR)),,kdp-interior book-release-tool)
	@set -eu; \
	    mkdir -p -- "$(KDP_OUTPUT_DIR)"; \
	    stage=$$(mktemp -d "$(KDP_OUTPUT_DIR)/.gilgamesh-publish.XXXXXX"); \
	    trap 'rm -rf -- "$$stage"' EXIT; \
	    interior="$$stage/gilgamesh-interior-vectorized.pdf"; \
	    wrap="$$stage/gilgamesh-cover-vectorized.pdf"; \
	    if test -n "$(COVER_INTERIOR)"; then \
	        install -m 644 -- "$(COVER_INTERIOR)" "$$interior"; \
	        qpdf --check "$$interior"; \
	        fonts=$$(pdffonts "$$interior"); \
	        if test -n "$$(printf '%s\n' "$$fonts" | sed '1,2d')"; then \
	            echo 'The print interior must have its fonts outlined.' >&2; exit 1; \
	        fi; \
	    else \
	        "$(BOOK_RELEASE)" vectorize "$(KDP_SOURCE)" "$$interior"; \
	    fi; \
	    $(KDP_COVER) "$$interior" "$$wrap"; \
	    (flock 9; mv -f -- "$$interior" "$$wrap" "$(KDP_OUTPUT_DIR)/") 9>"$(KDP_OUTPUT_DIR)/.publish.lock"


book-release-tool:
	@if test "$(BOOK_RELEASE)" = "$(BOOK_RELEASE_FALLBACK)" && test ! -d src/logos-demos; then \
	    mkdir -p src && git clone --depth 1 --branch master https://github.com/logos-demos/logos-demos.git src/logos-demos; \
	fi
	@test -x "$(BOOK_RELEASE)" || { echo 'Set BOOK_RELEASE to the executable book-release helper.' >&2; exit 1; }

define build-gilgamesh-ebook
	(set -eu; mkdir -p build; work=$$(mktemp -d build/.gilgamesh-ebook.XXXXXX); \
	    trap 'rm -rf -- "$$work"' EXIT; \
	    $(PYTHON) source/gilgamesh/gilgamesh/bin/ebook.py > "$$work/book.tex"; \
	    "$(BOOK_RELEASE)" ebook "$$work/book.tex" "$(1)" \
	        --resource-path=source/gilgamesh/gilgamesh --toc-depth=1 --split-level=1 \
	        --metadata=title:Gilgamesh --metadata=lang:en \
	        --css=source/gilgamesh/gilgamesh/tex/ebook.css \
	        --epub-embed-font=source/gilgamesh/bin/fonts/NotoSansCuneiform-Regular.ttf)
endef

gilgamesh-ebook: book-release-tool
	@$(call build-gilgamesh-ebook,runtime/gilgamesh.epub)

publish: gilgamesh-publish

gilgamesh-publish: rebuild-gilgamesh book-release-tool publish-kdp
	@mkdir -p runtime
	@set -eu; stage=$$(mktemp -d "runtime/.gilgamesh-publish.XXXXXX"); \
	    trap 'rm -rf -- "$$stage"' EXIT; \
	    "$(BOOK_RELEASE)" vectorize "build/gilgamesh.pdf" "$$stage/gilgamesh-vectorized.pdf"; \
	    if test "$(PUBLISH_EBOOK)" != 0; then \
	        $(call build-gilgamesh-ebook,$$stage/gilgamesh.epub); \
	        mv -f -- "$$stage/gilgamesh.epub" "runtime/gilgamesh.epub"; \
	    fi; \
	    mv -f -- "$$stage/gilgamesh-vectorized.pdf" "$(VECTOR_PDF)"

check:
	$(MAKE) -C source/gilgamesh/gilgamesh check

install: build
	install -d "$(DEST)"
	for pdf in $(PDFS); do install -T -m 644 "$$pdf" "$(DEST)/$$(basename "$$pdf")" || exit; done

develop: build
	install -d "$(DEST)"
	for pdf in $(PDFS); do ln -sfnT "$(CURDIR)/$$pdf" "$(DEST)/$$(basename "$$pdf")" || exit; done

uninstall:
	for book in $(BOOKS); do rm -f -- "$(DEST)/$$book.pdf" || exit; done

clean:
	rm -f -- $(PDFS)
	$(MAKE) -C source/gilgamesh/gilgamesh clean

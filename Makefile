.DEFAULT_GOAL := open

BOOKS := gilgamesh
PREFIX ?= $(HOME)/.global
ROOT_OPEN ?= xdg-open
PYTHON ?= python3
DEST := $(DESTDIR)$(PREFIX)/share/doc/old-books/gilgamesh
PDFS := $(addprefix build/,$(addsuffix .pdf,$(BOOKS)))
REBUILDS := $(addprefix rebuild-,$(BOOKS))

PUBLISH_EBOOK ?= 1
BOOK_RELEASE_FALLBACK := src/logos-demos/bin/book-release
BOOK_RELEASE ?= $(or $(firstword $(wildcard $(ROOT)/src/logos-demos/logos-demos/bin/book-release ../../logos-demos/logos-demos/bin/book-release)),$(BOOK_RELEASE_FALLBACK))

.PHONY: help open open-pdf pdf build rebuild install develop uninstall clean check $(BOOKS) $(REBUILDS) gilgamesh-publish gilgamesh-ebook book-release-tool
help:
	@printf '%s\n' 'Books: $(BOOKS)' \
	    'make BOOK opens its PDF; make rebuild-BOOK typesets the editable sources.' \
	    'make BOOK-publish builds outlined PDF and EPUB; PUBLISH_EBOOK=0 builds PDF only.' \
	    'make BOOK-ebook builds EPUB only. Release files go to runtime/.' \
	    'make build | check | install | develop | uninstall | clean'

pdf open open-pdf: gilgamesh

$(BOOKS): %: build/%.pdf
	"$(ROOT_OPEN)" "$<"

build: $(PDFS)

build/%.pdf: editions/%.pdf
	install -D -m 644 "$<" "$@"

rebuild: $(REBUILDS)

rebuild-gilgamesh:
	$(MAKE) -C source/gilgamesh/gilgamesh build-pdf
	install -D -m 644 source/gilgamesh/gilgamesh/build/master.pdf build/gilgamesh.pdf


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

gilgamesh-publish: rebuild-gilgamesh book-release-tool
	@mkdir -p runtime
	@set -eu; stage=$$(mktemp -d "runtime/.gilgamesh-publish.XXXXXX"); \
	    trap 'rm -rf -- "$$stage"' EXIT; \
	    "$(BOOK_RELEASE)" vectorize "build/gilgamesh.pdf" "$$stage/gilgamesh-vectorized.pdf"; \
	    if test "$(PUBLISH_EBOOK)" != 0; then \
	        $(call build-gilgamesh-ebook,$$stage/gilgamesh.epub); \
	        mv -f -- "$$stage/gilgamesh.epub" "runtime/gilgamesh.epub"; \
	    fi; \
	    mv -f -- "$$stage/gilgamesh-vectorized.pdf" "runtime/gilgamesh-vectorized.pdf"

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

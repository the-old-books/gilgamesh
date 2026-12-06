.DEFAULT_GOAL := open

BOOKS := gilgamesh
PREFIX ?= $(HOME)/.global
ROOT_OPEN ?= xdg-open
DEST := $(DESTDIR)$(PREFIX)/share/doc/old-books/gilgamesh
PDFS := $(addprefix build/,$(addsuffix .pdf,$(BOOKS)))
REBUILDS := $(addprefix rebuild-,$(BOOKS))

.PHONY: help open open-pdf pdf build rebuild install develop uninstall clean check $(BOOKS) $(REBUILDS)
help:
	@printf '%s\n' 'Books: $(BOOKS)' \
	    'make BOOK opens its PDF; make rebuild-BOOK typesets the editable sources.' \
	    'make build | check | install | develop | uninstall | clean'

open open-pdf: gilgamesh
pdf: build/gilgamesh.pdf

$(BOOKS): %: build/%.pdf
	"$(ROOT_OPEN)" "$<"

build: $(PDFS)

build/%.pdf: editions/%.pdf
	install -D -m 644 "$<" "$@"

rebuild: $(REBUILDS)

rebuild-gilgamesh:
	$(MAKE) -C source/gilgamesh/gilgamesh build-pdf
	install -D -m 644 source/gilgamesh/gilgamesh/build/master.pdf build/gilgamesh.pdf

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

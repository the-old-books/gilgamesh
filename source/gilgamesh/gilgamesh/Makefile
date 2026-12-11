.DEFAULT_GOAL := all
.DELETE_ON_ERROR:
SHELL := $(shell command -v bash)
PYTHON ?= python3
LATEX ?= lualatex
BUILD ?= build
INCLUDE_COVER ?= 1
export TEXMFVAR := $(abspath $(BUILD)/texmf-var)

TEX := $(shell find . -path './build' -prune -o -name '*.tex' -print)
DATA := corpus.json.gz $(wildcard src/0-library-of-erech/p*.json) sources/george-sign-values.json.gz
SHARED := $(wildcard ../bin/shared/*.tex ../bin/shared/*.lua ../bin/fonts/*) ../ld-logo.tex
LATEXFLAGS := -interaction=nonstopmode -halt-on-error -file-line-error -recorder -jobname=master -output-directory=$(BUILD)

.PHONY: all open view build-pdf pdf check clean help
all: open

$(BUILD)/verses.lua: bin/interlinear.py $(DATA)
	$(PYTHON) bin/interlinear.py prepare --output "$@"

$(BUILD)/master.pdf: Makefile $(TEX) $(SHARED) tex/interlinear.lua $(BUILD)/verses.lua $(wildcard preface/images/* preface/fonts/* img/*)
	@mkdir -p "$(BUILD)" "$(TEXMFVAR)"
	@set -e -o pipefail; for pass in 1 2 3 4; do \
		$(LATEX) $(LATEXFLAGS) '\def\LogosIncludeCover{$(INCLUDE_COVER)}\def\GilgameshDataFile{$(BUILD)/verses.lua}\input{master.tex}' 2>&1 | tee "$(BUILD)/latex-console.log"; \
		if [ $$pass -ge 2 ] && ! grep -Eq 'Rerun to get|Rerun LaTeX|Label\(s\) may have changed|There were undefined references' "$(BUILD)/master.log"; then break; fi; \
	done
	@$(PYTHON) bin/interlinear.py check-pdf --build "$(BUILD)"
	@echo "Built $(BUILD)/master.pdf"

build-pdf pdf: $(BUILD)/master.pdf

open view: build-pdf
	cp "$(BUILD)/master.pdf" master.pdf
	@xdg-open "$(abspath master.pdf)" >/dev/null 2>&1 &

check:
	$(PYTHON) -m unittest discover -s tests -p test_interlinear.py -v
	$(PYTHON) bin/interlinear.py check

clean:
	rm -f $(addprefix $(BUILD)/master.,aux log out fls pdf) "$(BUILD)/verses.lua" "$(BUILD)/latex-console.log"

help:
	@printf '%s\n' 'make: build the complete interlinear book and open its PDF.' 'make build-pdf: build without opening.' 'make check: check source coverage, verse anchors, and commentary without building.' 'Edit commentary in the third argument of each Verse in tex/01-gilgamesh/.'

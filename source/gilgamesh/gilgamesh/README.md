# Gilgamesh: interlinear commentary edition

Run `make` here to build the complete book and open `build/master.pdf`.
`make build-pdf` builds without opening; `make check` checks the data and
verse structure without building. LuaLaTeX, Python 3, Poppler and the parent
repository's shared fonts/interior are required. The build reads local data;
it needs no network access.

This is an independent copy of `../01-gilgamesh`. The original is unchanged.
The dog-joke introduction and afterword retain their authored text and framing.
All 566 George translations and all 37 existing commentary blocks were
preserved byte for byte when the first verse argument was replaced.

Each verse now has four layers:

1. Sign-level transliteration, each reading directly above its sign.
2. Cuneiform, gray-coded per sign: preserved, damaged, restored, unreadable.
3. English word gloss in regular type, colored by its signs' most common shade.
4. Andrew George's complete translation of the passage.

Authored commentary follows in red. Word groups wrap together; long passages
continue across pages with their passage reference repeated. The 7 × 10 inch
page uses a compact vertical layout with ruled verse headings, no background
fills or enclosing frames. Word groups flow across the full available text
width, with compact spacing and a hanging indent on continuation rows.
Ancient source lines start with small inline numbers attached to their first
word, rather than forced row breaks. Typical four-line passages aim for two
evidence rows; longer passages wrap as needed without a fixed row count.
The evidence rows use black text, with damaged signs and readings in lighter
gray and restored signs and readings in pale gray. Each English gloss inherits the most frequent shade
actually printed among its signs; ties use the lighter shade, and absent
spellings produce pale glosses. Cuneiform is set at 8 pt, sign readings at
6.5 pt, and glosses at 6.75 pt. Normalized Akkadian words and alternative
English glosses are retained in the data but omitted from the layout.
George's translation and commentary remain at 10 pt, keeping the reading
text prominent. The reader's key follows the unchanged introduction.

## Editing

Edit `tex/01-gilgamesh/01.tex` through `12.tex`. The interface is:

```tex
\Verse
{01:1}
{
    \eP{He who saw the Deep, the country’s foundation, [who knew the proper ways,] was wise in all matters!}

    \eP{[Gilgamesh, who] saw the Deep, the country’s foundation, [who] knew the [proper ways, was] wise in all matters!}

    % Remaining Andrew George sentences…
}
{
    Your commentary. Ordinary paragraphs and footnotes work here.
}
```

Keep each complete sentence on one source line in `\eP{…}`, with a blank
line between sentences. Join poetic lines within a sentence; long sentences
wrap automatically to the available width. Dots marking lost text are not
sentence endings.

`01:1` is the stable **tablet:commentary-passage** key, not an ancient line
number. The verse heading also prints the Standard Babylonian source lines. Preserve
these keys when editing commentary. There is no translation-selection hook
in this edition: George is the English actually printed in the second argument.
The copied Sanders resources remain available for later editorial work.

## One source for each fact

- `src/0-library-of-erech/p000.json` through `p028.json` own the interlinear
  words, glosses, line boundaries, manuscript spellings and damage codes.
- `sources/george-sign-values.json.gz` maps sign values to Unicode glyphs.
- `corpus.json.gz` owns the existing mapping from commentary passages to
  source lines. It retains the older edition's detailed sign evidence.
- The chapter TeX owns the reading English and editable commentary.
- `bin/interlinear.py` joins those sources into `build/verses.lua`.
- `tex/interlinear.lua` renders passage → line → word → sign at typesetting
  time. `tex/interlinear.tex` owns the word measurements and page layout.

A `wc.cun` spelling is preferred; otherwise the first recorded `spell` variant
is used. Its `o/d/b/x` status survives sign by sign. A spelling not supplied by
the data is shown as **lost**, never guessed from normalized Akkadian. Gaps
and unreadable words remain visible. Determinatives are raised and retained,
not pronounced as extra syllables. Normalized readings and their editorial
brackets remain available in the source data.

## Limits of the inherited concordance

This layout exposes the evidence; it does not claim to recollate George's
translation. The inherited English revision sometimes shares a neighboring
original span with newly recovered English. Erech's current line reading and
its literal gloss can also differ from George. Retaining both is intentional.
The `partial` passage statuses are printed as source notes. The one retained
source reference absent from Erech (`SB II a1′`) is named explicitly; the two
supplied/catchline readings retain pale cuneiform and Akkadian but explicitly
lack English word glosses. No gloss is fabricated to bridge those gaps.

The old import/normalization and translation-selection commands in the copied
project do not understand the new first argument and are not build steps.
The local Makefile deliberately does not dispatch to the parent catalog,
where `01-gilgamesh` denotes the untouched original. Copied EPUBs, print
packages and older PDFs are historical artifacts, not this interlinear edition.
The current deliverable is **`build/master.pdf`**.

## Validation

`make check` exercises source damage, determinatives, missing spellings,
complete source-word preservation, all twelve tablets, stable verse anchors,
and explicit coverage gaps. Every PDF build also checks that all 566 George
translations were rendered and that the final log has no missing glyphs,
text overflow or unsettled references. Text remains selectable, including
cuneiform. These checks do not replace scholarly collation.

See the retained source history in `sources/PROVENANCE.md` and the original
`sources/second-edition-concordance.tsv`. The visual reference is
`syllable-level-and-word-level-transliteration.png`, from the
[Great Library reader](https://greatlibraryproject.com/epic-of-gilgamesh.html).

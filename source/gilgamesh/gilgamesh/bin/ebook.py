#!/usr/bin/env python3
"""Render the interlinear tablets and their commentary for Pandoc's LaTeX reader."""

from interlinear import ROMAN, ROOT, parse, passages

LATEX_ESCAPES = str.maketrans({
    "\\": r"\textbackslash{}", "{": r"\{", "}": r"\}", "%": r"\%", "&": r"\&",
    "#": r"\#", "$": r"\$", "_": r"\_", "^": r"\textasciicircum{}",
    "~": r"\textasciitilde{}",
})


def main():
    originals = passages()
    print(r"\newcommand{\eP}[1]{#1\par}")
    print(r"\newcommand{\cuneiform}[1]{\texttt{#1}}")
    for path in sorted((ROOT / "tex/01-gilgamesh").glob("*.tex")):
        tablet = ROMAN[int(path.stem) - 1]
        print(rf"\section{{Tablet {tablet}}}")
        text = path.read_text(encoding="utf-8")
        for args in parse(text):
            reference, english, notes = (text[start:end].strip() for start, end in args)
            passage = originals[reference]
            print(rf"\subsection{{{reference}}}")
            print(passage["reference"].translate(LATEX_ESCAPES), end="\n\n")
            for line in passage["lines"]:
                for word in line["words"]:
                    signs = "".join(
                        (sign["glyph"] if sign["state"] != "x" else "") or "□"
                        for sign in word["signs"]
                    ) or "□"
                    display = word["display"].translate(LATEX_ESCAPES)
                    gloss = word["gloss"].translate(LATEX_ESCAPES)
                    print(rf"\cuneiform{{{signs}}} {display} — {gloss}\par")
                print()
            if passage["note"]:
                print(passage["note"], end="\n\n")
            print(english, end="\n\n")
            print(notes, end="\n\n")


if __name__ == "__main__":
    main()

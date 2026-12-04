# Fonts for the closing wordmarks

These are static, glyph-only subsets. Each keeps its original outlines, names,
copyrights and OFL license. `provenance.json` records source versions and SHA-256
hashes of the source files and bundled subsets. No system font lookup is needed
for the special characters in either wordmark.

| Bundled subset | Characters | Source |
| --- | --- | --- |
| `NotoSans-LogosDemos.ttf` | Λ U+039B, ʌ U+028C, Δ U+0394, ϻ U+03FB, ɯ U+026F, L U+004C, Γ U+0393, Ꞁ U+A780, ⅃ U+2143 | Existing root `fonts/noto-sans-regular.ttf`, [Noto Sans](https://fonts.google.com/noto/specimen/Noto+Sans); [license](OFL-NotoSans.txt). |
| `NotoSansOldItalic-LogosDemos.ttf` | 𐌌 U+1030C | [Google Fonts file](https://github.com/google/fonts/blob/main/ofl/notosansolditalic/NotoSansOldItalic-Regular.ttf), [Noto Sans Old Italic](https://fonts.google.com/noto/specimen/Noto+Sans+Old+Italic); [license](OFL-OldItalic.txt). |
| `DoHyeon-LogosDemos.ttf` | ㅅ U+3145 | [Do Hyeon](https://fonts.google.com/specimen/Do+Hyeon), [Google Fonts file](https://github.com/google/fonts/blob/main/ofl/dohyeon/DoHyeon-Regular.ttf); [license](OFL-DoHyeon.txt). |
| `NotoSansCanadianAboriginal-LogosDemos.ttf` | ᒧ U+14A7 | Existing root `fonts/noto-sans-canadian-aboriginal.ttf`, [Noto Sans Canadian Aboriginal](https://fonts.google.com/noto/specimen/Noto+Sans+Canadian+Aboriginal); [license](OFL-CanadianAboriginal.txt). |

Noto Sans Korean was checked first. Its ㅅ has a curved stem; Do Hyeon's straight
chevron preserves the requested mountain shape. All other mountain letters use
Noto Sans families, including the already bundled `logos/fonts/NotoSansBrahmi-Regular.ttf`
for 𑀕 U+11015. The already bundled `logos/fonts/NotoSerifCJKtc-Regular.otf` covers
听 U+542C, 话 U+8BDD and 乖 U+4E56 in the mock academic address.

The TeX macros in `../style.tex` select each script explicitly and align the
visible glyphs to a common baseline. Consonants are 0.72 em tall; the four ʌ
vowels are 0.54 em tall. The underlying characters remain literal Unicode,
including lowercase San ϻ and the manuscript's distinct Ꞁ, ᒧ and ⅃. The
quadrant mark uses Γ Ꞁ / L ⅃ exactly as written in the manuscript.

To recreate a subset with the version of fontTools in `logos/requirements.txt`,
use the corresponding source file and the characters from the table:

```sh
python -m fontTools.subset SOURCE.ttf --text='CHARACTERS' \
  --name-IDs='*' --name-languages='*' --name-legacy --layout-features='*' \
  --output-file=SUBSET.ttf
```

This is font preparation only; it does not build the book.

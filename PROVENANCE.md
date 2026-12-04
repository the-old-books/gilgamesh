# Provenance

The 196-page Gilgamesh edition and its sources were copied from the local We The Nameless checkout at `logos/gilgamesh`.

The sign-by-sign damage data comes from the Great Library Project's Gilgamesh reader, captured locally as Library of Erech JSON. All 29 input files, `p000.json` through `p028.json`, match the files first checked into We The Nameless under `logos/0-library-of-erech/` in commit `34040a22c9ede6753793e4c0abffb7e6e24a286a`. Their witness and spelling fields also match the live chunks checked on December 4, 2026. [Great Library Project reader](https://greatlibraryproject.com/epic-of-gilgamesh.html) · [First JSON chunk](https://greatlibraryproject.com/chunks/gilgamesh/p000.json)

The Great Library Project credits the underlying Akkadian text to the electronic Babylonian Library edition of A. R. George, revised by G. Rozzi and E. Jiménez in 2022, and lists CC BY-NC-SA 4.0 as that edition's license. [Edition credits](https://greatlibraryproject.com/book/gilgamesh/)

The build reads those inputs from `source/gilgamesh/gilgamesh/src/0-library-of-erech/`. The original witness and sign codes are described in the [cuneiform source notes](source/gilgamesh/gilgamesh/sources/PROVENANCE.md#cuneiform).

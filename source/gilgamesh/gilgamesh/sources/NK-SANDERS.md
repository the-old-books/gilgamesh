# Sandars on the George verse divisions

The source is the supplied [gilgamesh-nk-sanders.pdf](../translations/gilgamesh-nk-sanders.pdf),
whose credit names N. K. Sandars, Penguin Classics, pp. 61–125. Its SHA-256 is
`d58aac2f44a2b8d860ce46c2c1a3eb412f7b67fb9dd1d55fa288c6421990336a`.
It differs from the older local edition's PDF. The requested PDF supplies all
wording and punctuation here. Physical line breaks are joined and page numbers
and section headings are separated from narrative text. Apparent source typos
remain unchanged. The extraction is reproducible with `pdftotext -layout`.

The eight narrative sections contain 17,892 words. All 2,001 glossary words
are retained in `nt/nk-sanders/glossary.md`; the glossary is reference matter,
outside the verse blocks. Section titles are retained in the frozen source.
`make translations-check` compares a fresh extraction with that source and
verifies that every narrative character belongs to exactly one span. Whitespace
is normalized for extraction, then covered along with the text. Gaps, overlaps,
duplicate rows, changed references and altered source wording stop preparation.

The [alignment manifest](nk-sanders-alignment.json) records 429 corresponding
reference passages, 137 explicit absences, and 59 lettered additions. All 566
George numbers remain present. "Corresponding" means a reviewed narrative
counterpart; Sandars's composite prose is not a new word-for-word collation of
George's cuneiform. `adapted` and `reordered` fields preserve those distinctions.
The compact [concordance](../nt/nk-sanders/alignment.tsv) records every passage.
`make translations-review` produces a TSV with both complete English texts.

## Decisions that prevent false matches

- The prologue combines and reorders knowledge, creation and wall descriptions.
  Matching text follows George's order here; the source offsets preserve
  Sandars's order for reconstruction and review.
- Sandars places the first forest arrival before her dreams. George's tablet
  order is retained, with distinct bull and mountain-rescue additions. The
  third dream remains the third dream; later repeated travel formulas are not
  filled with copies of earlier English.
- Repeated warnings, laments and accomplishments are matched by speaker and
  occurrence. The extra accomplishments formula in Siduri's conversation is
  `10:14a`, not text borrowed from the later conversations with the boatman or
  Uta-napishti. The closing reprise remains `11:82a`, not a second prologue.
- Enkidu's tears after the divine council are `7:1b`; Gilgamesh's removal of
  clothing and tears correspond to `7:9`. They are different actors.
- The killing of Humbaba corresponds to `5:49`; Enkidu's command to kill him
  corresponds to `5:44`. The additional discussion of radiance has its own
  insertion. Presenting the head to Enlil follows the reference raft passage.
- Sandars has Urshanabi beat his own head; George has Gilgamesh strike the
  boatman. The former is an addition, not a verified counterpart to the latter.
- Sandars's Death of Gilgamesh follows her return to Uruk as `11:82b–g`.
  George's separate Akkadian Tablet XII retains its original and commentary;
  all seven of its Sanders English rows are explicitly empty.

The older local reviewed Sandars concordance supplied contextual ancient-line
identities and qualifications. Those have been frozen in `legacy_evidence`,
with its path and checksum, and checked against the current George edition and
the requested PDF. They do not assert a fresh sign-level alignment. A cached
local sentence model helped inspect candidate parallels during preparation;
the saved boundaries are explicit editorial data. No model, network access or
neighboring Sandars edition is needed to check or build this selection.

## Provenance of additional material

The notes use Sandars's own source discussion alongside the existing frozen
Babylonian, SEAL and Sumerian evidence. Sources identify traditions and parallels;
they do not turn a composite English passage into an attested Babylonian line.

| Material | Basis for the small grey note |
| --- | --- |
| Shamash's beauty and Adad's courage (`1:13a`) | Sandars discusses the Hittite divine endowments and the weather god's courage, using Akkadian names in her version. [Her Remarks on this Version](https://erenow.org/ancient/epicofgilgamesh/10.php) and [Appendix: Sources](https://erenow.org/ancient/epicofgilgamesh/21.php). |
| Bread, wine, grooming, wedding and wrestling expansions | Old Babylonian Pennsylvania material; retained `old-babylonian-II.json.gz` and Sandars's appendix. |
| Weapons and departure blessings | Old Babylonian Yale material; retained `old-babylonian-III.json.gz` and Sandars's appendix. |
| Kingship dream and final death | The separate Sumerian [Death of Gilgamesh, ETCSL 1.8.1.3](https://etcsl.orinst.ox.ac.uk/section1/tr1813.htm). |
| Prayer for a lasting name, sleep in the forest, successive cedars, mercy debate and Enlil's response | Sumerian [Gilgamesh and Huwawa A, ETCSL 1.8.1.5](https://etcsl.orinst.ox.ac.uk/section1/tr1815.htm), adapted in Sandars. |
| Bull dream and rescue beneath the mountain | Tell Harmal and Schoyen Old Babylonian parallels in the retained concordance; the supplied George transcription also discusses the earlier dream versions. The note distinguishes the rescue from the waterskin motif. |
| Dream fashioned for Enkidu | A different interpretation of the dream-shelter lines, identified as a reading difference rather than a separate recovered poem. |
| Humbaba's radiance and the bird-and-chicks debate | Old Babylonian Tell Ischali material, identified in Sandars's appendix and the retained SEAL concordance. |
| Gods' council and Enkidu's death sentence | Hittite recension, identified in Sandars's appendix and the supplied George Tablet VII supplement. |
| Bailiff simile, Dilmun description and Enlil's complaint about human noise | Sandars identifies borrowings from the Assyrian Vision of the Nether World, the Sumerian Deluge, and Atrahasis respectively in her Remarks. |
| Shamash encounter, Siduri's advice and boatman expansions | Old Babylonian Sippar/Meissner tradition; retained `old-babylonian-VA-BM.json.gz`. Longer composite elaborations remain qualified in the evidence. |

The source notes print in small upright type at 50% grey in both colour and
monochrome selections. Unknown origins remain unassigned. Consecutive additions
from the same episode can share a note; the machine-readable provenance remains
attached to each passage. The reference chapter TeX and all authored commentary
were retained without edits. Verification uses text checks and synthetic TeX
fixtures; the book itself has not been built.

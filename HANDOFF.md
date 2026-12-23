# Project handoff: Bernays Gabelsberger transcription and translation

## 1. Mission

The long-term goal is to produce a source-critical edition of all available Paul Bernays lecture manuscripts written in Gabelsberger shorthand. For every manuscript page, the edition should provide:

1. the original source image (or a clearly identified crop);
2. a diplomatic attempt to read the shorthand;
3. a normalized German expansion;
4. an English translation;
5. the mathematical formulas, copied independently and exactly;
6. a reading log that distinguishes sign evidence from contextual reconstruction;
7. explicit uncertainty and references to the supplied Gabelsberger resources.

Do **not** silently turn a plausible mathematical paraphrase into a claimed shorthand reading. The previous assessment was that the formulas were read well but the Gabelsberger prose was sometimes inferred from the mathematics. This project must make every attempted prose reading auditable.

## 2. Current primary corpus

The photographs currently supplied form a complete continuous sequence for manuscript pp. **82–125** of Bernays's *Mathematische Logik*, Göttingen 1929/30, archive signum **Hs 973:212**. This is 44 manuscript pages in 22 two-page photographs.

The lecture manuscript as a whole has 125 pages. Therefore manuscript pp. **1–81 are not represented by primary photographs in the current project sources**. The existing TeX transcription contains text for earlier pages, but that text cannot be rechecked palaeographically without those photographs.

The other lecture mentioned in the same TeX file, *Mathematische Logik* (1927?), has 108 pages. No primary photographs of that manuscript are currently supplied either.

### Photograph-to-manuscript-page crosswalk

Use the uploaded filename, not the numerical prefix that the workspace may add. Each image contains an even-numbered left page and the following odd-numbered right page.

| Photograph | Manuscript pages |
|---|---:|
| `P3060507.JPG` | 82–83 |
| `P3060508.JPG` | 84–85 |
| `P3060509.JPG` | 86–87 |
| `P3060510.JPG` | 88–89 |
| `P3060511.JPG` | 90–91 |
| `P3060512.JPG` | 92–93 |
| `P3060513.JPG` | 94–95 |
| `P3060514.JPG` | 96–97 |
| `P3060515.JPG` | 98–99 |
| `P3060516.JPG` | 100–101 |
| `P3060517.JPG` | 102–103 |
| `P3060518.JPG` | 104–105 |
| `P3060519.JPG` | 106–107 |
| `P3060520.JPG` | 108–109 |
| `P3060521.JPG` | 110–111 |
| `P3060522.JPG` | 112–113 |
| `P3060523.JPG` | 114–115 |
| `P3060524.JPG` | 116–117 |
| `P3060525.JPG` | 118–119 |
| `P3060526.JPG` | 120–121 |
| `P3060527.JPG` | 122–123 |
| `P3060528.JPG` | 124–125 |

All photographs inspected in this handoff were 4608 × 3456 pixels. Preserve the originals. Make derived left-page and right-page crops for the edition; deskew or perspective-correct only derived copies.

## 3. Resource manifest

### Primary manuscript images

- `P3060507.JPG` through `P3060528.JPG`: manuscript pp. 82–125, mapped above.
- Treat these as the controlling evidence wherever they disagree with a prior transcription.

### Existing transcriptions and compiled PDFs

- `PB-MathLog27-30.tex`: main working transcription of the 1927? and 1929/30 Göttingen lectures. At inspection it had 4,402 lines and 87 occurrences of `TBC`. The section for manuscript pp. 82–125 begins by searching for the page label `82.)`; it contains substantial prose and formulas, but many gaps and some contextual guesses.
- `PB-MathLog27-30.pdf`: compiled version of the preceding TeX source (81 PDF pages). Use it for orientation, not as primary evidence.
- `PB-Zurich34-35.tex`: working transcription for the Zürich 1934 and 1934–35 lectures. At inspection it had 3,829 lines and 19 occurrences of `TBC`.
- `PB-Zurich34-35.pdf`: compiled version of that TeX source (67 PDF pages).
- `readme.txt`: the depositor's description of the source set and reference works.

The existing TeX files are valuable candidate readings. They must not be treated as certified transcriptions. Check every proposed word against the photograph and record corrections explicitly.

### Shorthand manuals and lexical aids

- `Gabelsberger1834.pdf` — Franz Xaver Gabelsberger, *Anleitung zur deutschen Redezeichenkunst oder Stenographie* (1834), 594 PDF pages. It has two separately numbered parts. Known useful locations:
  - Part II, printed p. 76 (PDF p. 242): alphabet;
  - Part II, printed p. 80 (PDF p. 246): consonant–vowel placement/combination principles;
  - Part II, printed pp. 87–88 (PDF pp. 254–255): larger combination tables.
  - The `readme.txt` describes p. 80 as a combination table; direct inspection showed that the larger table is on printed pp. 87–88. Always cite both printed and PDF page numbers.
- `RuessBuchScans.pdf` — Dr. Ferd. Ruess, *Stenographisches Handwörterbuch, System Gabelsberger*, 158 PDF pages. This is the main German-longhand-to-shorthand word dictionary currently supplied. Known comparison anchors used in earlier work include the printed entries `Axiom` (p. 15), `Form` (p. 67), `Funktion` (p. 71), `Menge` (p. 144), and `wahr/Wahrheit` (p. 281). Verify the scan/PDF location before quoting an entry.
- `Weizmann1915stenobuch.pdf` — Karl Ludwig Weizmann, teaching manual, 67 PDF pages. Printed pp. 126–129 (PDF pp. 63–64) are especially useful for foreign words, prefixes, suffixes, inflection, and compressed formations such as `-tion` and `-ität`.
- **Missing resource:** `readme.txt` says that two dictionaries, Schiff and Ruess, were supplied. Only Ruess is present in the current project-source list. Obtain the Schiff dictionary if possible and add its full filename and bibliographic description here.

### Earlier derivative output

An earlier source-critical companion was saved under these names:

- `Bernays_Gabelsberger_evidence_pp82-93.pdf`
- `Bernays_Gabelsberger_evidence_pp82-93.tex`
- `Bernays_Gabelsberger_evidence_pp82-93_source.zip`

It covers manuscript pp. 82–93 with facsimiles, attempted German expansions, English renderings, and token-level confidence notes. It is an intermediate research artifact, not a final transcription. In particular, its p. 86 prose is labelled contextual reconstruction and the bottom prose on p. 93 remains unresolved. Recover these files from the project's saved files if they are not in the local workspace.

There was also an earlier pair named `Bernays_MathLog_pp82-91_transcription.tex` and `Bernays_MathLog_pp82-91_transcription.pdf`. Treat that pair as superseded working material unless a reading can be verified against the photographs.

## 4. Editorial model for every manuscript page

Each page should have the following seven blocks in this order.

### A. Source identification

Record:

- manuscript and archive signum;
- manuscript page number;
- exact photograph filename and whether it is the left or right leaf;
- derived crop filename;
- any blur, shadow, fold, cancellation, marginal addition, or perspective problem.

### B. Facsimile

Include the full page at readable resolution. Use additional line or word crops when the reading depends on a small sign. Never replace the full-page source with a crop.

### C. Formula transcription

Transcribe formulas independently from the prose. Preserve variable case, quantifier style, bars, indices, implication/equivalence signs, cancellations, and line breaks when they matter. If the symbol is ambiguous, show the image and mark the ambiguity instead of normalizing it silently.

### D. Diplomatic Gabelsberger reading

Attempt the German sign by sign, retaining Bernays's wording and abbreviations as far as recoverable. Use:

- `⟨…⟩` for an unread span;
- `[Wort?]` for a doubtful candidate;
- a struck-out or explicitly labelled form for cancelled text;
- a note for insertions and marginal text.

Do not repair grammar at this stage.

### E. Normalized German

Give a readable German expansion with modern spacing and expanded shorthand. Put editorial supplements in square brackets. State when a complete sentence is only a contextual reconstruction.

### F. English translation

Translate the normalized German, but preserve technical distinctions. Keep the German technical term in parentheses on first occurrence when the English equivalent is debatable. Do not translate unresolved shorthand by guessing from the mathematics.

### G. Evidence and confidence log

For every consequential or uncertain word, give:

| Token or phrase | Reading | Confidence | Evidence |
|---|---|---|---|
| outline/crop ID | proposed German | H / M / L | Gabelsberger page; Ruess or Schiff headword; Weizmann rule; parallel Bernays occurrence; contextual support |

Use confidence as follows:

- **H (high):** the outline is clear and has a direct manual/dictionary or repeated-manuscript match;
- **M (medium):** the stem or most signs are supported, but inflection/abbreviation is reconstructed;
- **L (low):** the proposal is mainly contextual or the outline is visually ambiguous;
- **U (unread):** no responsible reading yet.

## 5. Reading method

Use the resources in this order:

1. **Segment the line.** Mark formula regions, prose outlines, punctuation, insertions, and cancellations before trying to read words.
2. **Read sign features.** Compare stroke direction, height, position, joining, vowel placement, and final forms with Gabelsberger Part II. Do not begin from the expected mathematical sentence.
3. **Propose a German stem.** Search Ruess for the base word. Remember that dictionaries often list `Haus`, not inflected forms such as `Hauses`.
4. **Reconstruct morphology.** Use Weizmann for prefixes, suffixes, foreign formations, and omitted intermediate syllables. Add Schiff when it becomes available.
5. **Compare Bernays's hand.** Build a project lexicon from repeated outlines in these pages. A repeated Bernays outline is often more reliable than an ideal printed outline.
6. **Check grammar and mathematics last.** Context can rank two sign-supported candidates; it cannot substitute for sign evidence.
7. **Record failure openly.** Leave a span unresolved rather than converting a logical connection into fabricated German.

Maintain a cumulative lexicon with these fields: normalized German, inflected manuscript form, page/line, crop, shorthand image, reference entry, confidence, and notes on Bernays's personal variant.

## 6. Current content status and priorities

### Pages 82–93

- A first source-critical pass exists in `Bernays_Gabelsberger_evidence_pp82-93.*`.
- Strongest direct anchors occur in the discussion of logical functions, sets, truth/falsity, axioms, and the decision problem on pp. 88–92.
- Revisit all medium- and low-confidence tokens. Do not promote the contextual proof reconstruction on p. 86 into a diplomatic reading.
- The bottom clause on p. 93 is unresolved and should remain so until read from the signs.

### Pages 94–125

- All source photographs are now present.
- The existing `PB-MathLog27-30.tex` gives candidate text and formulas for much of this sequence, but still includes numerous `TBC` markers and placeholders such as `-formulas`.
- This sequence is the immediate next transcription task. Work page by page in numerical order, beginning with pp. 94–95 (`P3060513.JPG`).
- Topics visible in the existing transcription include Skolem and Löwenheim results, finite satisfiability in the monadic predicate calculus, Ackermann's investigation, categoricity, set-theoretic axioms, functions, replacement, coding of set theory, ordinals, and transition to second-order logic. These topics help with terminology but are not proof of any shorthand reading.

### Pages 1–81 and other manuscripts

- Obtain photographs for pp. 1–81 of Hs 973:212 before claiming a verified complete edition of the 1929/30 lecture.
- Obtain the 108-page primary manuscript for *Mathematische Logik* (1927?) if that lecture is also within “translate it all.”
- The Zürich TeX describes two further Gabelsberger manuscripts: *Grundzüge des Logikkalküls* (1934), 58 pages, Hs 973:218, and *Die Hilbertsche Beweistheorie und ihre neuere Entwicklung* (1934–35), 86 pages, Hs 973:219. Their primary manuscript photographs are not in the present source list. Acquire them before source verification.

## 7. Recommended production plan

### Phase 1: stabilize the pp. 82–125 corpus

- Create perspective-corrected, non-destructive page crops for all 44 pages.
- Assign stable crop IDs such as `Hs973-212_p094_l01_w03`.
- Complete pp. 94–125 with the seven-block page apparatus above.
- Recheck pp. 82–93 and merge corrections.
- Build the cumulative Bernays outline lexicon.

### Phase 2: integrate with the main transcription

- Preserve `PB-MathLog27-30.tex` as a source snapshot.
- Make changes in a new version-controlled master rather than overwriting the supplied file blindly.
- Replace `TBC` only when there is a source-backed reading. If unresolved, use an explicit editorial marker and link it to the crop/evidence log.
- Preserve Bernays's mathematical notation where possible; explain systematic normalization in an editorial preface.
- Compile and visually inspect every revised PDF page against its manuscript facsimile.

### Phase 3: complete the manuscripts

- Acquire missing source images and the Schiff dictionary.
- Process Hs 973:212 pp. 1–81, then the 1927? manuscript.
- Process the Zürich manuscripts Hs 973:218 and Hs 973:219 if they are part of project scope.
- Maintain separate source-critical editions until each lecture is stable; merge only at publication stage.

## 8. Suggested working layout

```text
gabel1/
├── HANDOFF.md
├── sources/
│   ├── manuscripts/originals/
│   ├── manuals/
│   └── prior-transcriptions/
├── derived/
│   ├── page-crops/
│   └── word-crops/
├── transcription/
│   ├── pages/p082.md ... p125.md
│   ├── lexicon.tsv
│   └── unresolved.tsv
├── edition/
│   ├── Bernays_MathLog_1929-30_critical.tex
│   └── assets/
└── builds/
```

Original images must remain byte-for-byte unchanged. Derived assets should retain the source filename and page number in their metadata or filename.

## 9. QA checklist

Before marking a page complete, verify:

- [ ] the page number and source photograph are correct;
- [ ] the full-page facsimile is present and legible;
- [ ] every formula was checked directly against the image;
- [ ] prose is separated into diplomatic, normalized German, and English layers;
- [ ] uncertain readings are visibly marked;
- [ ] each low/medium-confidence technical word has evidence or a stated reason;
- [ ] dictionary headwords are not mistaken for complete inflected forms;
- [ ] contextual reconstruction is labelled as such;
- [ ] cancellations, insertions, and marginalia are described;
- [ ] the PDF was rendered and visually compared with the source;
- [ ] the page contributes new verified forms to the cumulative lexicon.

## 10. Definition of “complete”

A page is not complete merely because its mathematics has been reconstructed. It is complete only when the shorthand prose has been attempted sign by sign, gaps are explicit, the German and English layers are distinct, and the reader can inspect the source and evidence for every disputed passage.

The entire project is complete only when every in-scope manuscript page has this apparatus and all missing primary images have been obtained. With the present sources, the maximum fully source-verifiable range is Hs 973:212, pp. **82–125**.

## 11. Immediate next-worker checklist

1. Recover `Bernays_Gabelsberger_evidence_pp82-93_source.zip` from saved files.
2. Create and verify page crops for `P3060513.JPG` (pp. 94–95).
3. Locate the candidate p. 94–95 text in `PB-MathLog27-30.tex` by searching for `94.)` and `95.`.
4. Produce a diplomatic reading before consulting the candidate prose.
5. Check every proposed technical stem against Ruess and every reconstructed ending against Weizmann/Gabelsberger.
6. Add the page facsimiles, German attempts, English translations, and evidence logs to the critical edition.
7. Continue sequentially through `P3060528.JPG` (pp. 124–125).
8. Request the Schiff dictionary and manuscript photographs for pp. 1–81.

---

Handoff prepared from the project sources available on 22 December 2026. If the source inventory changes, update Sections 2, 3, and 6 before continuing transcription.

# Changelog

## Unreleased — 2026-12-06

- `demo.html`, after feedback on the script: scene 2 is "Same name, same text?" (subtitle "Resolving
  fuzzy textual identities across scholarly lists") and shows Genesis Rabbah together with Genesis Rabbah – Vayehi in
  each inventory; scene 4 is shorter; scene 5 opens with "How to map actual occurrences of fuzzily defined entities",
  drops the name-mention node, and says the disagreement is documented, not resolved; scene 7 says why there is no
  single "part of" statement; new scene 9, "Next steps". 10 scenes.
- `demo.html`, scene 3: the record shown is Genesis Rabbah – Vayehi, as "a complex case"; attested / hypothetical
  is off the scene (the count, the dashed names and the status row) until it is clarified.
- Portal tour, step 1: "The disagreement between inventories is documented, not cleaned up as noise" (was "is the
  object of study, not noise to clean up"), in both languages.

## Unreleased — 2026-12-05

- `demo.html`: 9 scenes. The Turtle scene and the two optional Oppenheimer 128 scenes are out for now (the O key and
  `?opp` with them). Scene 4 asks how to model the link between a composition and its physical embodiments. Scene 6
  builds in steps: one statement (subject, predicate, object), then the Bible tree and the referenced texts, then the
  family; predicates by plain names (refers to = `mdr:aboutScripture`, part of = `skos:broader`, memberOfFamily).
  "Attested or hypothetical" is off the list of what was added to BIBFRAME for now.
- Portal demo mode (`?demo` only): switches the interface to English; larger key and legend; column headings that
  would collide drop to a second row, and one past an edge is pulled in. Without `?demo` nothing changes.

## Unreleased — 2026-12-04

- **Demo companion page** `demo.html` (new): a visual walk-through for the MIDRASH TAU demo, in 11 scenes with light
  versions of the portal's views (coverage matrix, composition record, Turtle, Bible tree), handing off to the live
  graph at `index.html?demo#graph`. Same keys as the demo mode; English with a Hebrew switch (L). Its numbers and
  statuses are filled from `zenodo-deposit-v1/midrash-rdf-v1.ttl` by `tools/build_demo_page.py` (new). The portal
  itself is unchanged.
- Oppenheimer 128, two optional scenes, skipped unless switched on (O, or `?opp` in the address): the analysis of the
  manuscript, and its ten main works against the eight inventories. The works and their passage counts come from the
  Oppenheimer-128 project's draft mapping (named in the builder); their statuses are read from the TTL.

## Unreleased — 2026-12-03

- **Portal demo mode** for the MIDRASH TAU demo, only when the address has `?demo` (for example
  `index.html?demo#graph`): the global graph opens full screen at step 1 of 12; right arrow, PageDown or Space
  moves on, left arrow or PageUp goes back, Home restarts. Steps 2–7 frame one column at a time (inventories,
  compositions, boxes, families, Mazal, referenced texts) and fade the rest a little; step 8 selects Genesis
  Rabbah – Vayehi; steps 9–11 select Exodus Rabbah in the majority view, then as Encyclopaedia Judaica and as
  Strack–Stemberger have it. A caption names each step in the interface language. Without `?demo` nothing changes.

## Unreleased — 2026-12-01

Family layer rebuilt from the source spreadsheet's "Family" column, two sub-families added, and two terms
renamed. Triple count 9,224 → 9,563 → 9,584. No URI was renamed or removed.

**Second update, same day (sub-families and terms):**

- **Sub-families.** New property `mdr:subFamilyOf` (Mishpacha → Mishpacha, sub-property of `bf:relation`)
  and two sub-families, at the project manager's request: `mdr:Mishpacha_DeuteronomyRabbah` (Deuteronomy
  Rabbah, Deuteronomy Rabbah Lieberman) within Midrash Rabbah, and `mdr:Mishpacha_Tanhuma` (Tanhuma–Yelamdenu,
  Printed Tanhuma Constantinople and Mantua, Tanhuma Buber) within Tanhuma–Yelamdenu. Members keep their
  direct membership in the parent family. 25 families, 307 `mdr:memberOfFamily` links; ontology 136 → 143
  triples, data 9,427 → 9,441. SHACL: a sub-family has at most one parent. `csv/families.csv` gains a
  `parent_family_uri` column.
- **"Catalog" is now "inventory"** in labels, comments, documentation and the portal (Hebrew stays מאגר; the
  stray Hebrew "קטלוג(י)" forms became מאגר). `rdfs:label` of `mdr:Catalog` is "Inventory"; `mdr:hasCatalogEntry`,
  `mdr:catalogEntryFor` and `mdr:inCatalog` are labelled "has inventory entry", "inventory entry for" and
  "in inventory". The URIs, CSV file and column names stay.
- **"Subject" is now "referenced text"** (Hebrew נושא → טקסט נדרש, draft) for the Bible book or rabbinic text
  a composition is about. `bf:subject`, `mdr:aboutScripture` and `mdr:aboutRabbinicText` stay; "subject" in
  the RDF sense (the subject of a triple) is unchanged.
- Portal: the global graph labels each family bar directly, gives each family its own colour, joins the
  family dots of a composition in several families, and moves the "also inside …" and "⇄" notes into the
  tooltip. The family panel shows parent and sub-families. Then, after review: selecting a composition keeps only
  its own stretch of each family bar (from its row up to the family's name) and fades other rows' dots and lines;
  family names slant at 50° instead of standing vertical; the containment boxes (most inventories place the
  compositions inside a box under the bold one at its top) are slate and dashed instead of orange, so they no longer
  read as families; the legend reads "Box: entries nested in the bold composition’s entry (most inventories)"; the "Inventories that agree" column heading is removed (the "Notes" heading of a single inventory's view stays). The reset
  button moved from the panel header into the graph's own bar, next to "Full screen", so it works in full screen. Selecting a composition no
  longer lights the copy of its families and referenced texts drawn on the other side of the graph.
- Built with `tools/update_families.py` (now also writes the ontology file and `ns.ttl`) and
  `tools/rename_terms_2026_12_01.py`.

**First update:**

- **23 families instead of 2.** The two existing families keep their URIs and labels
  (`mdr:Mishpacha_MidrashRabbah`, `mdr:Mishpacha_TanhumaYelamdenu`); 21 are new. `mdr:memberOfFamily`
  links: 25 → 301; 154 of the 159 compositions belong to at least one family.
- **A composition may belong to several families.** The SHACL profile's `sh:maxCount 1` on
  `mdr:memberOfFamily` is removed; the ontology already allowed it.
- **Spelling normalised in family names** (URIs and English labels): "Tannitic"/"Tannaitic" → one
  family, Tannaitic Midrash; "Enumaration" → Enumeration; "Yemanite" → Yemenite; "II Temple" → Second
  Temple. The Hebrew labels of the 21 new families are drafts awaiting review.
- **Two memberships removed, following the sheet:** Exodus Rabbah and Exodus Rabbah Part 1 are no
  longer in Midrash Rabbah (Part 2 still is). To be confirmed with the researcher.
- Rows are matched to compositions by Hebrew name: the sheet's IDs were renumbered after the build
  (27 rows), and two compositions (Aggadat Hanukkah, Ma'aseh Torah) have no row in the sheet now. Both
  are reported by `tools/update_families.py`; no identifier was changed.
- Built with `tools/update_families.py` from the snapshot `tools/sheet-families-2026-12-01.tsv`.

## 5.1.0 — 2026-07-26

Corrections against an updated source spreadsheet, plus review fixes. Triple count 9,038 → 9,224.

- **Esther Zuta separated from Genesis Rabbati.** In the source spreadsheet the literary-unit number
  for אסתר זוטא had lost a digit, turning 1.21 (Esther) into 1.1 (Genesis), so the two compositions
  collided on the identifier `1.1:3:1.0`. The Turtle carried a full block for each of them, but both
  used the same IndexEntry and Mazal URIs, so RDF merged them: seven entries ended up with two
  owners and several with two coverage statuses. With the corrected identifier `1.21:3:1.0` the two
  are now distinct throughout. This alone resolves most of the register: reused IndexEntry URIs
  15 → 8, conflicting coverage statuses 7 → 3, duplicate identifiers 2 → 1, SHACL results 33 → 19,
  and the issue register 88 → 75. The remaining cases all trace to `150:T`, which the researcher has
  not yet separated.
- **Row 41 English title** updated to "Pesikta Rabbati on the Ten Commandments".

- **Attestation stated explicitly on every composition.** The model previously omitted
  `mdr:attestationStatus` for attested works and treated its absence as meaning "attested". That
  conflicted with the way absence is read everywhere else in this dataset, where a missing
  statement means "not yet mapped" and never a default value: the same signal carried two opposite
  meanings in one file. All 159 rows of the source spreadsheet were reviewed for attestation, so
  the value is known in every case and is now written out: 157 `mdr:Attested`, 2
  `mdr:Hypothetical`. Absence of the property now means only "not yet reviewed".

- **`bf:subject` materialised.** Both `mdr:aboutScripture` (69 assertions) and
  `mdr:aboutRabbinicText` (5) were already declared `rdfs:subPropertyOf bf:subject`, so every one
  of those statements was already a `bf:subject` statement by entailment — but `bf:subject` was
  never written to the file, so a consumer without a reasoner got nothing. The 74 statements are
  now written explicitly alongside the specific properties. This adds no meaning the graph did not
  already carry; it closes the gap between what the guide promised ("compatible with any
  BIBFRAME-aware tool for subject-based retrieval") and what the file delivered. The domain
  distinction between scriptural and rabbinic subjects is preserved.
- **Guide corrected.** The `bf:subject` section stated that `bf:subject` was used on instances and
  that `mdr:aboutScripture` was "not used on instances". The file did the exact opposite.

- **Emptied source cells.** Three catalog cells were deliberately cleared in the source
  (`3:2:1.0`/MRT, `2:3:1.0`/Wikipedia, `1.1-5:8:1.0`/Wikipedia). An empty cell means the
  Hibbur–Catalog pair is not mapped, so the corresponding IndexEntries were removed — the same
  convention already applied to `1.25:2:1.1`/Friedberg and `321:T`/Responsa. Those three
  compositions now hold seven entries and are reported under `catalog_link_count`.

- **Hypothetical compositions.** The source marker `<חיבור משוער>` was previously parsed as an
  ordinary catalog listing, which produced 11 spurious `Standalone` IndexEntries. It is now read
  as a statement about the composition: `מדרש איוב` and `מדרשי ילמדנו` carry
  `mdr:attestationStatus mdr:Hypothetical`, and the 11 IndexEntries were removed — those
  Hibbur–Catalog pairs are simply not mapped. Attestation is independent of coverage: both works
  still hold Standalone entries in the catalogs that do list them.
- **Manuscript witness removed.** `mdr:Witness_1.21_7_1.0` was an ordinary composition with a
  misleading name. It is now `mdr:Hibbur_UnknownMidrashEsther`,
  "מדרש אסתר לא נודע (כת\"י וינה 26:4, דפים 1א - 8א)", typed `mdr:Hibbur` with
  `mdr:aboutScripture mdr:Concept_Esther`. With no instances left, the `mdr:ManuscriptWitness`
  class was dropped from the ontology altogether, along with its legend row and node styling in
  the portal, its section in the guide, and `csv/manuscript_witnesses.csv`. All 159 resources are
  `mdr:Hibbur`; nothing in the package is typed `bf:Item`.
- **Renamed** `מדרש פטירת אהרון` → `פטירת אהרון` and `מדרש פטירת משה` → `פטירת משה`.
- **Corrected** Friedberg entry #63 ("מדרש פטירת משה"), which was attached to `14:T`
  (פטירת אהרון) instead of `240:T` (פטירת משה).
- **Coverage-status display labels.** Added `skos:altLabel` short Hebrew forms
  (`עצמאי` / `כלול` / `חסר`) alongside the full `rdfs:label` values, so the portal's display
  terms are now declared in the RDF instead of diverging from it silently.
- **SHACL** exempts hypothetical compositions from the eight-catalog-links warning.
- Regenerated all serializations, CSV exports, the validation register (86 → 75 issues) and the
  portal projection from the corrected Turtle.
- Fixed the portal's Triples table and Schema→classes view, which rendered empty because
  `DATA.triples` rows were addressed as objects rather than arrays.

## 5.0.0 — 2026-07-20

- Preserved the supplied V5 Turtle graph without changing scholarly assertions.
- Added standard RDF serializations and named-graph distributions.
- Added normalized CSV exports and CSVW metadata.
- Added SHACL shapes, structural validation reports and issue register.
- Added DCAT 3/VoID metadata and an RO-Crate 1.3 wrapper.
- Added DataCite 4.7, Zenodo and citation templates.
- Corrected the documentation copy's V6/V5 mismatch and one invalid family URI in a SPARQL example.

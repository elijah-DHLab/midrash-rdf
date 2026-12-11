# Midrash RDF

A BIBFRAME-aligned RDF knowledge graph describing **159 midrashic compositions**, their
coverage in **eight reference inventories** of rabbinic literature, textual-family
membership, external authority identifiers, and scriptural / rabbinic referenced text indexing.
All labels are given in Hebrew and English.

Maintained by the **Elijah DH Lab**.

| | |
|---|---|
| **Namespace** | `https://elijah-dhlab.github.io/midrash-rdf/ns#` |
| **Version** | 1.0.0 — first public release |
| **Archived at** | Zenodo — https://doi.org/10.5281/zenodo.25050309 |
| **License** | CC BY 4.0 |
| **Data portal** | https://elijah-dhlab.github.io/midrash-rdf/portal/ |

---

## This repository has two jobs

**1. It owns the vocabulary namespace.** Every URI in the dataset begins with
`https://elijah-dhlab.github.io/midrash-rdf/ns#`, and GitHub Pages serves `index.html`
and `ns.ttl` at that address so the namespace resolves to something meaningful.

**2. It is the working copy of the dataset.** The RDF, documentation and issue register
live here under version control, so corrections have a history and problems can be
tracked as GitHub issues. The citable, frozen copy is the Zenodo deposit.

Use the Zenodo DOI when citing. Use this repository when working.

---

## Layout

```
├── index.html                        namespace document (served at the namespace URI)
├── ns.ttl                            the vocabulary — always current
├── rdf/
│   ├── midrash-rdf-v1.ttl            authoritative graph, 9,584 triples
│   ├── midrash-ontology-v1.ttl       schema only (TBox), 143 triples
│   └── midrash-data-v1.ttl           instances only (ABox), 9,441 triples
├── documentation/
│   └── midrash-rdf-guide-v1.html     technical reference
├── validation/
│   ├── known-data-issues.csv         register of unresolved conflicts
│   └── checksums-sha256.txt          checksums of the files in the Zenodo deposit
├── deposit/
│   └── scholarly-rationale.pdf       scholarly rationale for v1.0.0
├── CITATION.cff
└── .zenodo.json
```

`ns.ttl` and `rdf/midrash-ontology-v1.ttl` are currently identical. They are kept
separate on purpose: `ns.ttl` is the *live* vocabulary served at the namespace and will
track future revisions, while `rdf/midrash-ontology-v1.ttl` is the frozen v1.0.0
snapshot that matches the Zenodo deposit.

The ontology / data split is a partition, not a duplication — the union of
`midrash-ontology-v1.ttl` and `midrash-data-v1.ttl` is exactly `midrash-rdf-v1.ttl`.
All three parse cleanly under rdflib and Apache Jena.

---

## Dataset summary

- **9,584** RDF triples
- **159** compositions (`mdr:Hibbur`) — 157 attested, 2 hypothetical
- **1,247** inventory entries (`mdr:IndexEntry`) across 8 inventories —
  430 standalone, 138 subsumed, 682 confirmed absent
- **85** authority identity records (National Library of Israel)
- **28** SKOS concepts across 3 schemes (Tanakh, Mishnah, Talmud)
- **25** families, two of them sub-families (e.g. Midrash Rabbah, Tanhuma–Yelamdenu, Smaller Midrashim); a composition may belong to several

---

## The core model

Coverage of a composition in an inventory is a three-place relation — composition, inventory,
and a status meaningful only for that pair — so it is reified as a resource following the
W3C n-ary relations pattern:

```
mdr:Hibbur  ──mdr:hasCatalogEntry──▶  mdr:IndexEntry  ──mdr:inCatalog──▶  mdr:Catalog
                                             │
                                             └──mdr:coverageStatus──▶  mdr:CoverageStatus
```

A composition never points at an inventory directly. Adding a ninth inventory adds one
`mdr:Catalog` individual and up to 159 `mdr:IndexEntry` resources — no ontology change,
no modification of existing triples.

`mdr:IndexEntry` is deliberately **not** a subclass of `bf:Instance`: an inventory entry is
a third party's statement *about* a composition, not a material embodiment *of* it.

### Negative findings are asserted

RDF is open-world, so a missing triple means "unknown", not "false". Because this dataset
is about presence *and absence* in inventories, negatives are stated explicitly:

| Situation | Encoding |
|---|---|
| Reviewed, treated independently | `IndexEntry` + `mdr:Standalone` |
| Reviewed, folded into another entry | `IndexEntry` + `mdr:Subsumed` + `mdr:subbedUnder` |
| Reviewed, not present | `IndexEntry` + `mdr:Absent` |
| Not yet reviewed | no `IndexEntry` |

Queries that count coverage must filter on `mdr:coverageStatus` — counting
`mdr:hasCatalogEntry` links counts *reviews*, not coverage.

Full rationale, URI conventions and SPARQL recipes: `documentation/midrash-rdf-guide-v1.html`.

---

## Quick start

```bash
pip install rdflib
```

```python
from rdflib import Graph, Namespace
MDR = Namespace("https://elijah-dhlab.github.io/midrash-rdf/ns#")

g = Graph()
g.parse("rdf/midrash-rdf-v1.ttl", format="turtle")

q = """
SELECT ?catalog ?status WHERE {
  mdr:Hibbur_AggadatBereshit mdr:hasCatalogEntry ?e .
  ?e mdr:inCatalog ?cat ; mdr:coverageStatus ?st .
  ?cat rdfs:label ?catalog . FILTER(lang(?catalog) = "en")
  ?st  rdfs:label ?status  . FILTER(lang(?status)  = "en")
}
"""
for row in g.query(q, initNs={"mdr": MDR}):
    print(row)
```

---

## Known issues

Conflicts in the source data were **not** silently corrected. They are recorded so they
stay visible and reviewable — see `validation/known-data-issues.csv`.

| Issue | Count | Severity |
|---|---|---|
| Duplicate composition identifier (`"150:T"`) | 2 compositions | error |
| Reused `IndexEntry` URIs | 8 | error |
| Conflicting coverage status on one entry | 3 | error |
| Compositions with fewer than 8 inventory reviews | 8 | warning |
| `mdr:Subsumed` entries with no `mdr:subbedUnder` target | 54 | warning |

All three errors share one root cause: `mdr:Hibbur_AggadatHanukkah` and
`mdr:Hibbur_StoryOfHanukkah` both carry `dcterms:identifier "150:T"`. Because entry URIs
are minted from the source identifier, that collision propagates. **Whether these are two
compositions or one is a scholarly question, not a technical one.**

Corrections and disagreements are welcome as issues on this repository.

---

## Namespace policy

The namespace carries **no version number**, deliberately. A URI denotes an entity, not a
release: `mdr:Hibbur_AggadatBereshit` is the same composition in every version. URIs are
never rewritten between releases — corrections change the statements made about a
resource, never the resource's identifier.

New terms may be added in later versions. Existing terms are not removed or redefined; if
a term's meaning must change, a new term is minted instead.

Dereferenceability and identity are separate concerns. Nothing in RDF requires a URI to
resolve for the graph to be valid, and consumers should not assume a network fetch is
possible.

---

## Versioning

Semantic versioning: **major** for changes to class or property semantics, **minor** for
new inventories, compositions or concept schemes, **patch** for corrections to existing
assertions. Each release is deposited on Zenodo with its own version DOI under a shared
concept DOI.

## Citation

Cite version 1.0.0 by its DOI: https://doi.org/10.5281/zenodo.25050309. See `CITATION.cff`.

## License

Creative Commons Attribution 4.0 International (CC BY 4.0):
https://creativecommons.org/licenses/by/4.0/

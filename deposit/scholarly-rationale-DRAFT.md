# Scholarly Rationale — Midrashic Compositions RDF Dataset v1.0.0

> **DRAFT SKELETON.** This is a structural outline with the technical and data-derived
> content filled in and the scholarly argument left for the project team. Sections
> marked **[WRITE]** require domain expertise and bibliographic judgement that cannot be
> supplied from the data alone. Once complete, export to `scholarly-rationale.pdf`.

---

## 1. Introduction

### 1.1 The problem

**[WRITE]** State the scholarly problem. Suggested shape: the corpus of midrashic
literature has no agreed inventory. Different reference works disagree about what
counts as a discrete composition, which texts are independent works versus sections of
larger ones, and which titles refer to the same text. A researcher who asks "how many
midrashim are there, and which ones?" gets a different answer from every authority.
These disagreements are not noise — they encode substantive scholarly positions about
the transmission and redaction of the corpus.

### 1.2 What this dataset does

It makes those disagreements queryable. For each of 159 compositions it records, inventory
by inventory, whether that authority treats the text as an independent work, folds it into
another entry, or does not recognise it at all. The disagreement itself becomes data.

### 1.3 Scope and limits

**[WRITE]** State explicitly what the dataset does **not** claim:

- It is not a critical edition and contains no text.
- It does not adjudicate between inventories; where they disagree, both positions are recorded.
- Coverage is recorded at the level of the composition, not the passage.
- The 159 compositions are those in the project's working inventory; the boundaries of
  that inventory are themselves a scholarly position that this section should defend.

---

## 2. The eight inventories

**[WRITE]** For each inventory: what it is, its date and editorial programme, its
coverage principles, its known biases, and why it was selected. This is the section a
reviewer will scrutinise most closely — a reader must be able to judge whether a given
`mdr:Absent` reflects a considered editorial judgement or a difference in scope.

| Inventory | URI | Identifiers issued | To document |
|---|---|---|---|
| Strack–Stemberger | `mdr:Catalog_Strack` | 73 | **[WRITE]** edition used; coverage principle |
| Midrash Registration Table | `mdr:Catalog_MRT` | 70 | **[WRITE]** provenance; who compiled it, when |
| Friedberg | `mdr:Catalog_Friedberg` | 69 | **[WRITE]** which Friedberg resource; access date |
| Encyclopaedia Judaica (M. D. Herr) | `mdr:Catalog_EJ` | 69 | **[WRITE]** edition; which articles were consulted |
| Wikipedia | `mdr:Catalog_Wikipedia` | 54 | **[WRITE]** language edition; snapshot date; justify inclusion of a non-scholarly source |
| Reizel | `mdr:Catalog_Reizel` | 46 | **[WRITE]** full bibliographic reference |
| Responsa Project | `mdr:Catalog_Responsa` | 40 | **[WRITE]** version; note that inclusion reflects digitisation priorities, not scholarly judgement |
| Bialik–Lerner | `mdr:Catalog_BialikLerner` | 9 | **[WRITE]** full reference; explain the low count — narrow scope or incomplete review? |

**[WRITE]** Address directly: the identifier counts vary by an order of magnitude
(73 down to 9). A reader needs to know whether this reflects genuine differences in
scope, differences in what the inventories assign identifiers to, or uneven review effort
on the project's part. Silence here invites the wrong inference.

---

## 3. Source criticism

### 3.1 The coverage vocabulary

Three values, and the judgement each one encodes:

- **Standalone** (430 entries) — the inventory treats the composition as an independent work.
- **Subsumed** (138) — the inventory discusses it inside another composition's entry.
  This is a substantive claim about the text's status, not a formatting choice.
- **Absent** (682) — the inventory was reviewed and does not treat the composition.

**[WRITE]** The hardest interpretive problem: *Absent* conflates several distinct
situations — the inventory rejects the composition's independence; the inventory's scope
excludes it; the inventory predates its identification; the compiler overlooked it.
Describe how these were handled in practice, and whether a future version should split
the value.

### 3.2 Attestation

157 compositions are marked attested, 2 hypothetical.

**[WRITE]** Name the two hypothetical compositions and give the argument for their
inclusion. State the criterion for "hypothetical" — inferred from citations in later
works? reconstructed from fragments? — and who applied it.

Note the modelling consequence, which is a scholarly point and not merely a technical
one: attestation is independent of coverage. A composition whose independent existence
is disputed may still hold a standalone entry in an inventory. The model keeps the two
claims separate rather than collapsing them into a single judgement.

### 3.3 Explicit negatives

682 of 1,247 entries — 55% of the dataset — record that a composition is *not* in a
inventory. This is deliberate. Under RDF's open-world assumption a missing statement
means "unknown", so asserting absence is the only way to distinguish "reviewed and not
found" from "not yet reviewed".

**[WRITE]** Note the labour implication: each of these 682 is a claim that someone
looked. Describe the review procedure and who carried it out.

### 3.4 Reliability and review procedure

**[WRITE]** Who compiled the data, over what period, with what training. Was any
portion double-checked? Was inter-annotator agreement measured? If not, say so — a
stated limitation is stronger than an unstated one.

---

## 4. Why RDF, and why this model

### 4.1 What the spreadsheet could not do

The source is a spreadsheet with one column per inventory. Three limitations motivated
the conversion:

1. **Extensibility.** Adding an inventory adds a column and requires revisiting every row.
2. **No place for qualification.** A cell holds one value; it cannot carry the page
   reference, the note, or the "subsumed under *which* entry" that the data actually needs.
3. **Not queryable across axes.** Questions combining coverage, family membership and
   referenced text — "which Genesis midrashim are recognised by Strack but absent from
   Friedberg?" — are not expressible.

### 4.2 Coverage as a three-place relation

The claim being recorded is not "this composition relates to this inventory" but "in this
inventory, this composition is treated in this way." Three participants plus a status.
RDF triples are binary, so the relation is reified as an `mdr:IndexEntry` resource
following the W3C n-ary relations pattern.

This is the central modelling decision and the one on which everything else depends. It
buys extensibility (a ninth inventory changes no existing triple) and a place to attach
qualification, at the cost of a two-hop traversal in every query.

### 4.3 Why BIBFRAME

**[WRITE]** Justify the alignment. Suggested points: BIBFRAME is the Library of
Congress successor to MARC and is the vocabulary Judaica cataloguing is moving toward;
the Work/Hub distinction maps cleanly onto composition/textual family; alignment makes
the dataset interoperable with national library data, including the NLI authority
records already referenced here. Contrast with the alternatives considered
(Schema.org — too coarse; Dublin Core — no relational structure; a purely bespoke
vocabulary — no interoperability).

### 4.4 Why a custom vocabulary on top

BIBFRAME has no construct for "treated / subsumed / absent in reference work X",
for attestation status, or for the specific referenced text axes this corpus needs. Rather than
borrow an approximate BIBFRAME term, the model mints `mdr:` terms and declares
`rdfs:subPropertyOf` links where a defensible parent exists.

The clearest case: an earlier revision modelled inventory entries as `bf:Instance` and
linked them with `bf:hasInstance`. This was withdrawn. In BIBFRAME an Instance is a
*material embodiment* of a work; an inventory entry is a third party's *statement about*
the work. The original modelling would have committed the graph to the claim that the
*Encyclopaedia Judaica*'s paragraph on a midrash is a manifestation of that midrash.
The correction — a dedicated `mdr:hasCatalogEntry` property and no BIBFRAME superclass
on `mdr:IndexEntry` — is the single most consequential revision in the project's
history and is worth narrating as such.

---

## 5. What the data shows

**[WRITE]** The section that turns a data deposit into a scholarly contribution. Run
the queries in the technical guide and report findings. Candidates:

- **Disagreement.** Which compositions are standalone in one inventory and absent from
  another? These are the live scholarly controversies, now enumerable.
- **Inventory profiles.** Coverage density per inventory, and what it reveals about each
  one's editorial programme.
- **Subsumption patterns.** 138 subsumed entries: are inventories folding the same texts
  into the same parents, or do they disagree about the hierarchy too?
- **Consensus core.** Compositions recognised as standalone by all eight — the
  uncontroversial centre of the corpus.
- **The margins.** Compositions absent from most or all inventories. Why are they in the
  project's inventory?

---

## 6. Limitations

State plainly. A reviewer will find these anyway.

- **Known data conflicts.** 75 registered issues, uncorrected by design. Chief among
  them: *Aggadat Hanukkah* and *The Story of Hanukkah* share the source identifier
  `"150:T"`, which propagates into 8 reused entry URIs and 3 entries carrying
  contradictory coverage statuses. **[WRITE]** — are these two compositions or one?
  The data question is a scholarly question.
- **Incomplete review.** 8 compositions have fewer than 8 inventory reviews.
- **Unresolved subsumption.** 54 of the 138 subsumed entries do not yet record which
  entry they are subsumed under.
- **Granularity.** Referenced text indexing follows the source, which mixes book-level and
  pericope-level assignment. Queries must traverse `skos:broader*` to compensate.
- **Coverage of the referenced text axes.** 69 compositions carry a scriptural referenced text and only
  5 a rabbinic one. **[WRITE]** — is this the corpus, or incomplete indexing?

---

## 7. Future work

**[WRITE]** Candidates: complete the
54 unresolved subsumption targets; add page-level references to entries; extend to
manuscript witnesses; link compositions to Sefaria, the NLI inventory and Wikidata;
split `mdr:Absent` into distinguishable sub-values; add editorial provenance per entry.

---

## 8. Availability

- **Deposit:** Zenodo, DOI **[TO BE RESERVED]**
- **Interactive interface:** https://kashi-noam.github.io/midrash-rdf-v5/
- **Technical documentation:** `midrash-rdf-guide-v1.html` in this deposit
- **License:** **[TO BE CHOSEN]**

## 9. Acknowledgements

**[WRITE]** Funders, institutions, collaborators, reviewers.

## 10. References

**[WRITE]** Full bibliographic references for all eight inventories, plus BIBFRAME, SKOS
and the W3C n-ary relations note.

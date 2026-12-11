# Validation report — Midrash RDF V5

- Generated: 2026-07-26
- RDF syntax: **valid**
- Triple count: **9,584**
- Ready for public release without intervention: **no**

## Checks

| Result | Severity | Check | Count | Detail |
|---|---|---|---:|---|
| PASS | error | Turtle syntax | 0 | Parsed successfully with RDFLib; 9,584 triples. |
| FAIL | error | Persistent project namespace | 0 | Current namespace is http://example.org/midrash#; replace it with a controlled persistent HTTPS namespace. |
| FAIL | error | Ontology metadata resource | 0 | No owl:Ontology resource with title, version, creators, dates, license and preferred namespace URI. |
| FAIL | error | Explicit license | 0 | No explicit dataset/ontology license is present in the RDF. |
| FAIL | warning | Eight inventory links per Hibbur | 6 | 6 Hibbur resources have an inventory-link count other than eight. Hypothetical compositions are exempt: no IndexEntry is created where the source marks a cell <חיבור משוער>. Cells left empty in the source are likewise unmapped. |
| FAIL | error | Exactly one coverage status per IndexEntry | 3 | 3 IndexEntry resources have more than one coverage status. |
| FAIL | error | Exactly one owner per IndexEntry URI | 8 | 8 IndexEntry URIs are linked from more than one resource. |
| FAIL | error | Unique Hibbur identifiers | 1 | 1 identifier value is reused by more than one Hibbur. |
| FAIL | warning | No unresolved TODO relations | 54 | 54 unresolved subbedUnder TODO comments remain in the source. |
| PASS | warning | Attestation status stated explicitly | 0 | All 159 Hibburim carry an explicit mdr:attestationStatus (157 Attested, 2 Hypothetical). Absence of the property is not used to mean anything. |
| FAIL | error | Documentation version matches V5 | 0 | The supplied V5 guide labels itself v6 in title/subtitle/statistics. |
| FAIL | error | Guide SPARQL example uses existing family URI | 0 | Guide references mdr:Mishpacha_MidrashRabbahTorah, but the graph uses mdr:Mishpacha_MidrashRabbah. |
| PASS | info | Blank nodes documented | 0 | 515 blank nodes are used for BIBFRAME identifier structures. This is legal RDF; their local labels are not stable identifiers. |

## Interpretation

The graph parses correctly, but publication requires a persistent namespace, explicit ontology/dataset metadata, a chosen license, and human review of the listed data conflicts. The CSV issue register identifies every affected resource.

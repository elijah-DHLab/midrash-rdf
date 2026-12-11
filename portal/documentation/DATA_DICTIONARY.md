# Data dictionary

## Core RDF resources

| Class | Meaning | Main properties |
|---|---|---|
| `mdr:Hibbur` | A discrete midrashic composition; subclass of `bf:Work` | `dcterms:identifier`, bilingual `rdfs:label`, `mdr:hasCatalogEntry`, referenced texts, family, Mazal |
| `mdr:Mishpacha` | A named family of related compositions; subclass of `bf:Hub` | bilingual label; members point to it with `mdr:memberOfFamily` (a composition may belong to several families); a sub-family points to its parent with `mdr:subFamilyOf` |
| `mdr:Catalog` | External inventory or reference work | bilingual label |
| `mdr:IndexEntry` | N-ary relation recording one resource's coverage in one inventory | `mdr:inCatalog`, `mdr:coverageStatus`, optional BIBFRAME identifier, optional `mdr:subbedUnder` |
| `mdr:Mazal` | Authority identity record | `mdr:inAuthorityFile`, BIBFRAME identifier |
| `skos:Concept` | Biblical or rabbinic referenced-text concept | `skos:prefLabel`, `skos:notation`, `skos:inScheme`, `skos:broader` |

## Coverage statuses

- `mdr:Standalone`: the inventory treats the composition as an independent entry.
- `mdr:Subsumed`: the composition is included or detailed under another entry.
- `mdr:Absent`: the composition is explicitly represented as absent from the inventory mapping.

## CSV projections

`works.csv` is one row per `mdr:Hibbur`. Multi-valued relationships are joined with ` | `.  
`catalog_entries.csv` is one row per `mdr:IndexEntry`, retaining multiple owners/statuses where conflicts exist.  
`triples.csv` is one row per RDF triple and records IRI/blank-node/literal type, language and datatype.

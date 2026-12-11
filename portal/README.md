# Midrashic Compositions RDF Dataset — Version 5.0.0

This package is a publication-, preservation- and deposit-oriented release built from the supplied Midrash RDF V5 graph. It contains the complete RDF graph, accessible exports, metadata and validation output.

A Hebrew version of this file is available as [`README_HE.md`](README_HE.md).

## Contents

- `rdf/midrash-v5.ttl` — the complete, human-readable Turtle source; this is the authoritative file.
- `rdf/midrash-v5.jsonld`, `.rdf`, `.nt` — the same graph as JSON-LD, RDF/XML and N-Triples.
- `rdf/midrash-v5.trig`, `.nq` — an RDF Dataset representation, with the ontology and the instance data in separate named graphs.
- `rdf/midrash-v5-ontology.ttl`, `midrash-v5-data.ttl` — schema (TBox) and instances (ABox) as separate distributions.
- `rdf/midrash-v5-shapes.ttl` — SHACL rules for validating the data.
- `csv/` — convenient research tables; `csv/triples.csv` preserves the full graph losslessly.
- `csv-metadata.json` — CSV on the Web (CSVW) description of the tables.
- `dataset-metadata.ttl` — DCAT 3 and VoID dataset/distribution metadata.
- `ro-crate-metadata.json` and `ro-crate-preview.html` — RO-Crate 1.3 package metadata.
- `documentation/` — the full RDF guide and the data dictionary.
- `validation/` — validation report and a resource-level issue register.
- `deposit/` — DataCite 4.7, Zenodo and CITATION.cff templates awaiting creator, license and DOI details.
- `tools/` — `migrate_namespace.py` (namespace replacement), `validate_basic.py` (basic checks) and `update_families.py` (rebuilds the family layer from the source spreadsheet's "Family" column; snapshot in `sheet-families-2026-12-01.tsv`).
- `index.html` — the interactive research portal (Hebrew/English).

## Dataset summary

- 9,584 RDF triples
- 159 midrashic compositions (`mdr:Hibbur`), each carrying an explicit attestation status: 157 `mdr:Attested`, 2 `mdr:Hypothetical`
- 1,247 inventory-entry resources across 8 inventories, carrying 1,255 Work–IndexEntry links
- 25 families, two of them sub-families (307 membership links; a composition may belong to several), 28 SKOS concepts, 85 authority identity records (Mazal / NLI)
- Package UUID: `urn:uuid:88e452a1-0d5f-5ca7-8c09-441f9b34a0ba`

## What must still be decided before publication

The graph is syntactically valid, but it must not be presented as final Linked Open Data without intervention:

1. **Persistent namespace.** All entities currently sit under `http://example.org/midrash#`. Replace it with an HTTPS namespace controlled by the project, or with a registered `w3id.org` redirect. A helper is included: `tools/migrate_namespace.py`.
2. **Creators and institutions.** Complete the full creator list, ORCIDs, affiliations, funders, publisher and contact.
3. **License.** No license has been assigned by this conversion. For open publication, CC BY 4.0 or CC0 are the usual candidates, subject to your decision and to the rights in the underlying sources.
4. **Research-level issues.** Conflicts were not silently corrected. The full list is in `validation/known-data-issues.csv`.
5. **DOI.** Reserve the DOI in the deposit repository, insert it into the deposit and citation metadata, and then build the final deposit package.

## Which file to use

- Semantic use: `rdf/midrash-v5.ttl`
- JSON-based development: `rdf/midrash-v5.jsonld`
- Tabular analysis: `csv/works.csv` and `csv/catalog_entries.csv`
- Preservation and deposit: the whole package as an RO-Crate

## Citation

Use the version-specific DOI assigned by the repository. Complete `deposit/CITATION.cff-TEMPLATE` after reserving the DOI.

## Technical note

The same RDF graph is supplied in multiple serializations for interoperability. The CSV entity tables are projections intended for analysis; `csv/triples.csv` is the complete tabular representation of every triple.

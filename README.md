# midrash-rdf

Namespace repository for the `mdr:` vocabulary used by the
**Midrashic Compositions RDF Dataset**.

Namespace URI: `https://elijah-dhlab.github.io/midrash-rdf/ns#`

Maintained by the Elijah DH Lab.

## Purpose

This repository exists to own and serve the vocabulary namespace. It is intentionally
minimal — it is not the dataset and not the data portal.

| File | Purpose |
|---|---|
| `index.html` | Human-readable namespace document, served at the namespace URI. |
| `ns.ttl` | The ontology (TBox) in Turtle. |

- **Dataset (archived, citable):** Zenodo — DOI to be assigned
- **Interactive data portal:** https://kashi-noam.github.io/midrash-rdf-v5/

## Namespace policy

The namespace carries **no version number**, deliberately. A URI denotes an entity, not a
release: `mdr:Hibbur_AggadatBereshit` is the same composition in every version of the
dataset. URIs are never rewritten between releases — corrections change the statements
made about a resource, never the resource's identifier.

New terms may be added in later versions. Existing terms are not removed or redefined; if
a term's meaning must change, a new term is minted instead.

## Setup

GitHub Pages must be enabled on this repository (Settings → Pages → deploy from `main`,
root folder) for the namespace URI to resolve.

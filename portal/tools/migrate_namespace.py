#!/usr/bin/env python3
"""Rewrite the project namespace in an RDF file without changing literals."""
import argparse
from pathlib import Path
from rdflib import Graph, URIRef

OLD = "http://example.org/midrash#"

def rewrite(term, new):
    if isinstance(term, URIRef) and str(term).startswith(OLD):
        return URIRef(new + str(term)[len(OLD):])
    return term

p = argparse.ArgumentParser()
p.add_argument("input")
p.add_argument("output")
p.add_argument("--new-namespace", required=True, help="Persistent HTTPS namespace ending in # or /")
a = p.parse_args()
if not a.new_namespace.startswith("https://"):
    raise SystemExit("Use a controlled persistent HTTPS namespace")
g = Graph().parse(a.input, format="turtle")
out = Graph()
for prefix, ns in g.namespace_manager.namespaces():
    out.bind(prefix, a.new_namespace if str(ns) == OLD else ns, replace=True)
for s, p_, o in g:
    out.add((rewrite(s, a.new_namespace), rewrite(p_, a.new_namespace), rewrite(o, a.new_namespace)))
out.serialize(destination=a.output, format="turtle", encoding="utf-8")
print(f"Wrote {len(out)} triples to {a.output}")

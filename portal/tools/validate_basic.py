#!/usr/bin/env python3
"""Basic repeatable structural checks for the Midrash RDF graph."""
from collections import defaultdict
from rdflib import Graph, Namespace, RDF, RDFS, DCTERMS
import sys
MDR=Namespace("http://example.org/midrash#")
g=Graph().parse(sys.argv[1], format="turtle")
works=list(g.subjects(RDF.type,MDR.Hibbur))
entries=list(g.subjects(RDF.type,MDR.IndexEntry))
problems=[]
for n in entries:
    if len(list(g.objects(n,MDR.coverageStatus))) != 1: problems.append(("status",n))
    if sum(1 for _ in g.subjects(MDR.hasCatalogEntry,n)) != 1: problems.append(("owner",n))
ids=defaultdict(list)
for n in works:
    for v in g.objects(n,DCTERMS.identifier): ids[str(v)].append(n)
for v,nodes in ids.items():
    if len(nodes)>1: problems.append(("duplicate_identifier",v))
print(f"triples={len(g)} works={len(works)} entries={len(entries)} problems={len(problems)}")
for kind,res in problems: print(kind,res)
raise SystemExit(1 if problems else 0)

"""Fill the data block of demo.html (the visual companion to the live demo, MIDRASH TAU, 13-14 Dec 2026) from the
authoritative deposit TTL, so every number and status on the page traces to zenodo-deposit-v1/midrash-rdf-v1.ttl.

The page itself is hand-written; this script only replaces the text between /*DEMO-DATA*/ and /*END-DEMO-DATA*/.
Usage (needs rdflib): python tools/build_demo_page.py [path/to/midrash-rdf-v1.ttl] [path/to/demo.html]"""
import json, re, sys
from pathlib import Path
from rdflib import Graph, Namespace, RDF, RDFS, URIRef
from rdflib.namespace import SKOS, DCTERMS

ROOT = Path(__file__).resolve().parent.parent
TTL = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'zenodo-deposit-v1' / 'midrash-rdf-v1.ttl'
PAGE = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'demo.html'
MDR = Namespace('https://elijah-dhlab.github.io/midrash-rdf/ns#')
BF = Namespace('http://id.loc.gov/ontologies/bibframe/')

g = Graph(); g.parse(TTL, format='turtle')
loc = lambda u: str(u).split('#')[-1]

def label(u, lang):
    for p in (RDFS.label, SKOS.prefLabel):
        for o in g.objects(u, p):
            if getattr(o, 'language', None) == lang: return str(o)
    for p in (RDFS.label, SKOS.prefLabel):
        for o in g.objects(u, p): return str(o)
    return loc(u)

def ident(node):
    for b in g.objects(node, BF.identifiedBy):
        v = g.value(b, RDF.value)
        if v is not None: return str(v)
    return None

INV_ORDER = ['Catalog_EJ', 'Catalog_Strack', 'Catalog_Reizel', 'Catalog_Friedberg', 'Catalog_BialikLerner',
             'Catalog_Wikipedia', 'Catalog_Responsa', 'Catalog_MRT']
cats = {loc(c): c for c in g.subjects(RDF.type, MDR.Catalog)}
assert set(cats) == set(INV_ORDER), sorted(cats)
inventories = [{'id': k, 'en': label(cats[k], 'en'), 'he': label(cats[k], 'he')} for k in INV_ORDER]

works = sorted(g.subjects(RDF.type, MDR.Hibbur), key=lambda w: str(g.value(w, DCTERMS.identifier) or ''))
entry_owner = {e: w for w in works for e in g.objects(w, MDR.hasCatalogEntry)}
STATUS = {'Standalone': 's', 'Subsumed': 'i', 'Absent': 'a'}

def entries(w):
    out = {}
    for e in g.objects(w, MDR.hasCatalogEntry):
        cat = loc(g.value(e, MDR.inCatalog)); st = loc(g.value(e, MDR.coverageStatus))
        d = {'st': STATUS.get(st, '?'), 'id': loc(e)}
        up = g.value(e, MDR.subbedUnder)
        if up is not None and up in entry_owner:
            d['under'] = {'en': label(entry_owner[up], 'en'), 'he': label(entry_owner[up], 'he'), 'id': loc(up),
                          'st': STATUS.get(loc(g.value(up, MDR.coverageStatus)), '?'), 'owner': loc(entry_owner[up])}
            un = ident(up)
            if un: d['under']['no'] = un
        n = ident(e)
        if n: d['no'] = n
        el = g.value(e, RDFS.label)
        if el is not None: d['entry'] = str(el)
        out[cat] = d
    return out

def chain(c):
    out = []
    while c is not None:
        out.append({'en': label(c, 'en'), 'he': label(c, 'he')}); c = g.value(c, SKOS.broader)
    return out

# every composition: one status letter per inventory, in INV_ORDER (the light coverage matrix)
matrix = []
for w in works:
    es = entries(w)
    matrix.append({'en': label(w, 'en'), 'he': label(w, 'he'),
                   'hyp': loc(g.value(w, MDR.attestationStatus) or '') == 'Hypothetical',
                   'row': ''.join(es.get(k, {}).get('st', '-') for k in INV_ORDER)})

def detail(local):
    w = MDR[local]
    assert (w, RDF.type, MDR.Hibbur) in g, local
    m = g.value(w, MDR.hasMazal)
    return {'id': local, 'en': label(w, 'en'), 'he': label(w, 'he'), 'entries': entries(w),
            'families': [{'en': label(f, 'en'), 'he': label(f, 'he')} for f in sorted(g.objects(w, MDR.memberOfFamily))],
            'about': [chain(c) for c in g.objects(w, MDR.aboutScripture)],
            'mazal': ident(m) if m is not None else None}

FOCUS = {'vayehi': 'Hibbur_BereshitRabbahVayechi', 'genesis': 'Hibbur_BereshitRabbah', 'exodus': 'Hibbur_ShemotRabbah'}
data = {
    'source': 'zenodo-deposit-v1/midrash-rdf-v1.ttl',
    'counts': {
        'triples': len(g), 'compositions': len(works),
        'entries': len(set(g.subjects(RDF.type, MDR.IndexEntry))),
        'families': len(set(g.subjects(RDF.type, MDR.Mishpacha))),
        'referenced': len(set(g.subjects(RDF.type, SKOS.Concept))),
        'mazal': len(set(g.subjects(RDF.type, MDR.Mazal))),
    },
    'inventories': inventories,
    'matrix': matrix,
    'focus': {k: detail(v) for k, v in FOCUS.items()},
}
# the parts of Exodus Rabbah (their labels start with the composition's own label)
data['exodusParts'] = [detail(loc(w)) for w in works
                       if label(w, 'en').startswith('Exodus Rabbah') and loc(w) != FOCUS['exodus']]

# Oppenheimer 128 (optional scenes). The rows below are copied from the draft mapping of the Oppenheimer-128 project
# (code repo pipeline/r5/mdr_mapping.tsv, 2026-11-23; its match types are a draft, not yet checked): the ten works with
# the most passages above the threshold that map to a single composition here. The passage counts are that file's
# passages_above_thr; the eight statuses are read from this TTL, not from the mapping.
# The manuscript-wide numbers come from the Oppenheimer-128 project's handoff (sources/handoffs/2026-11-18-handoff-
# oppenheim128.md) and its AGENTS.md "Current state" (2026-11-25).
OPP_ROWS = [  # (work in the analysis, Hebrew, passages above the threshold, match type, composition here)
    ('Pesikta de-Rav Kahana', 'פסיקתא דרב כהנא', 247, 'exact', 'Hibbur_PesiktaDeRavKahana'),
    ('Midrash HaGadol', 'מדרש הגדול', 138, 'exact', 'Hibbur_MidrashHagadol'),
    ('Yalkut Shimoni, Nach', 'ילקוט שמעוני, נ״ך', 124, 'broad', 'Hibbur_YalkutShimoni'),
    ('Yalkut Shimoni, Torah', 'ילקוט שמעוני, תורה', 90, 'broad', 'Hibbur_YalkutShimoni'),
    ('Pesikta Rabbati', 'פסיקתא רבתי', 70, 'exact', 'Hibbur_PesiktaRabbati'),
    ('Tanhuma (Buber)', 'תנחומא (בובר)', 40, 'exact', 'Hibbur_TanhumaBuber'),
    ('Otzar Midrashim (Eisenstein)', 'אוצר מדרשים (אייזנשטיין)', 36, 'exact', 'Hibbur_OtzarHamidrashim'),
    ('Derekh Eretz Rabbah', 'דרך ארץ רבה', 30, 'exact', 'Hibbur_DerekhEretzRabbah'),
    ('Bereshit Rabbati', 'בראשית רבתי', 23, 'exact', 'Hibbur_GenesisRabbati'),
    ('Lamentations Rabbah', 'איכה רבה', 20, 'exact', 'Hibbur_LamentationsRabbah'),
]
rows = []
for en, he, n, match, local in OPP_ROWS:
    w = MDR[local]
    assert (w, RDF.type, MDR.Hibbur) in g, local
    es = entries(w)
    rows.append({'en': en, 'he': he, 'n': n, 'match': match, 'id': local, 'hen': label(w, 'en'), 'hhe': label(w, 'he'),
                 'row': ''.join(es.get(k, {}).get('st', '-') for k in INV_ORDER)})
data['opp'] = {
    'rows': rows,
    'mapping': {'works': 36, 'exact': 25, 'close': 2, 'broad': 3, 'related': 1, 'none': 5},
    'ms': {'passages': 505, 'candidates': 2650, 'above': 1272, 'passagesAbove': 422, 'labels': 487,
           'units': 538, 'comparisons': 1226},
}

page = PAGE.read_text(encoding='utf-8')
blob = 'const D = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';'
new, n = re.subn(r'/\*DEMO-DATA\*/.*?/\*END-DEMO-DATA\*/', lambda _: '/*DEMO-DATA*/' + blob + '/*END-DEMO-DATA*/',
                 page, flags=re.S)
assert n == 1, 'data markers not found in ' + str(PAGE)
PAGE.write_text(new, encoding='utf-8')
print('demo data written:', data['counts'], 'exodus parts:', [p['en'] for p in data['exodusParts']])

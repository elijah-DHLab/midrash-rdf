#!/usr/bin/env python3
"""Rebuild the family layer (mdr:Mishpacha, mdr:memberOfFamily, mdr:subFamilyOf) from the source spreadsheet's
"Family" column, plus the sub-families listed in SUBFAMILIES below.

Only family statements change; every other statement and every existing URI stays as it is
(URIs are permanent; corrections change statements, not identifiers).

Input:  tools/sheet-families-2026-12-01.tsv  (verbatim snapshot of the sheet's name, ID and Family columns)
Edits:  rdf/midrash-v5.ttl                    (structured file, patched as text in the generator's style)
Writes: rdf/midrash-v5-ontology.ttl           (= the ontology section of midrash-v5.ttl, rdflib Turtle, as before)
        rdf/midrash-v5-data.ttl               (= midrash-v5.ttl minus the ontology, rdflib Turtle, as before)
        rdf/midrash-v5.nt / .rdf / .jsonld    (rdflib; JSON-LD with auto_compact, as before)
        rdf/midrash-v5.nq / .trig             (two named graphs, :data and :ontology, as before)
        zenodo-deposit-v1/midrash-{rdf,data,ontology}-v1.ttl  (the v5 files with the namespace string replaced, as before)
        midrash-rdf-repo/rdf/ and the namespace clone's rdf/  (byte copies of the deposit files; ns.ttl = the ontology)
        csv/works.csv, families.csv, triples.csv and the portal's DATA (family layer; triples synced with the graph)

Matching: a sheet row matches a composition by its Hebrew name (rdfs:label @he). The sheet's IDs were renumbered
after the build, so dcterms:identifier is only a cross-check; mismatches are reported, never rewritten here.
Family names are normalised (spelling only) through FAMILIES below; each normalisation is listed there.

Usage: python3 tools/update_families.py [--package DIR] [--namespace-clone DIR] [--dry-run]
"""
import argparse, csv, re, shutil, sys
from collections import OrderedDict
from pathlib import Path
from rdflib import Graph, Dataset, URIRef, Literal, Namespace
from rdflib.namespace import RDF, RDFS
from rdflib.compare import isomorphic

OLD_NS = 'http://example.org/midrash#'
NEW_NS = 'https://elijah-dhlab.github.io/midrash-rdf/ns#'
MDR = Namespace(OLD_NS)
GRAPH_BASE = 'urn:uuid:88e452a1-0d5f-5ca7-8c09-441f9b34a0ba'
ONTO_END = '###################################################################\n# INSTANCE DATA'

# sheet spelling -> (URI local name, English label, Hebrew label)
# The two families that already existed keep their URIs and labels.
# Spelling normalisations (decided 2026-12-01): "Tannitic"/"Tannaitic" -> one family; "Enumaration" -> "Enumeration";
# "Yemanite" -> "Yemenite"; "II Temple" -> "Second Temple". Hebrew labels of the new families are drafts for approval.
FAMILIES = OrderedDict([
    ('Midrash-Rabba',                   ('MidrashRabbah', 'Midrash Rabbah', 'מדרש רבה')),
    ('Tanhuma-Yelmanu',                 ('TanhumaYelamdenu', 'Tanhuma–Yelamdenu', 'תנחומא-ילמדנו')),
    ('Aggadic Commentary',              ('AggadicCommentary', 'Aggadic Commentary', 'פירוש אגדי')),
    ('Aggadic Midrash',                 ('AggadicMidrash', 'Aggadic Midrash', 'מדרש אגדה')),
    ('Aggadic Prose',                   ('AggadicProse', 'Aggadic Prose', 'סיפורת אגדית')),
    ('Amoraic Midrash',                 ('AmoraicMidrash', 'Amoraic Midrash', 'מדרש אמוראי')),
    ('Ashkenazi Library Midrashim',     ('AshkenaziLibraryMidrashim', 'Ashkenazi Library Midrashim', 'מדרשי הספרייה האשכנזית')),
    ('Asserted Text',                   ('AssertedText', 'Asserted Text', 'טקסט מוצהר')),
    ('Chronology',                      ('Chronology', 'Chronology', 'כרונולוגיה')),
    ('Enumaration Midrash',             ('EnumerationMidrash', 'Enumeration Midrash', 'מדרשי מניין')),
    ('Eschatology',                     ('Eschatology', 'Eschatology', 'אסכטולוגיה')),
    ('Hekhalot and Mysticism',          ('HekhalotAndMysticism', 'Hekhalot and Mysticism', 'ספרות ההיכלות ומיסטיקה')),
    ('Judeo-Arabic Midrash',            ('JudeoArabicMidrash', 'Judeo-Arabic Midrash', 'מדרש בערבית־יהודית')),
    ('Late Midrash',                    ('LateMidrash', 'Late Midrash', 'מדרש מאוחר')),
    ('Likutim',                         ('Likutim', 'Likutim', 'ליקוטים')),
    ('Medieval Midrash/Derashut/Musar', ('MedievalMidrashDerashutMusar', 'Medieval Midrash/Derashut/Musar', 'מדרש, דרשנות ומוסר בימי הביניים')),
    ('Midrash-halakha',                 ('MidrashHalakha', 'Midrash Halakha', 'מדרש הלכה')),
    ('Reworked II Temple Literature',   ('ReworkedSecondTempleLiterature', 'Reworked Second Temple Literature', 'עיבודים של ספרות בית שני')),
    ('Scroll Midrashim',                ('ScrollMidrashim', 'Scroll Midrashim', 'מדרשי מגילות')),
    ('Smaller Midrashim',               ('SmallerMidrashim', 'Smaller Midrashim', 'מדרשים קטנים')),
    ('Tannaitic Midrash',               ('TannaiticMidrash', 'Tannaitic Midrash', 'מדרש תנאי')),
    ('Tannitic Midrash',                ('TannaiticMidrash', 'Tannaitic Midrash', 'מדרש תנאי')),
    ('Targumic Midrash',                ('TargumicMidrash', 'Targumic Midrash', 'מדרש תרגומי')),
    ('Yalqutim (Anthologies)',          ('YalqutimAnthologies', 'Yalqutim (Anthologies)', 'ילקוטים')),
    ('Yemanite Midrashim',              ('YemeniteMidrashim', 'Yemenite Midrashim', 'מדרשי תימן')),
])
EXISTING = ['MidrashRabbah', 'TanhumaYelamdenu']   # written first, in their old order

# Sub-families: not in the sheet. Source: the project manager's request, relayed by Noam on 2026-12-01
# ("create a sub-family for Deuteronomy Rabbah and Deuteronomy Rabbah Lieberman; likewise Tanhuma and Tanhuma Buber").
# Noam's decisions the same day: "Tanhuma" = all four Tanhuma compositions; the Deuteronomy Rabbah sub-family sits
# under Midrash Rabbah. Members keep their direct membership in the parent family (stated in the sheet).
# local name -> (English label, Hebrew label, parent family local name, member Hibbur local names)
SUBFAMILIES = OrderedDict([
    ('DeuteronomyRabbah', ('Deuteronomy Rabbah', 'דברים רבה', 'MidrashRabbah',
                           ['Hibbur_DeuteronomyRabbah', 'Hibbur_DeuteronomyRabbahLieberman'])),
    ('Tanhuma',           ('Tanhuma', 'תנחומא', 'TanhumaYelamdenu',
                           ['Hibbur_TanhumaYelamdenu', 'Hibbur_PrintedTanhumaConstantinople',
                            'Hibbur_PrintedTanhumaMantua', 'Hibbur_TanhumaBuber'])),
])

def norm_he(s):
    s = s.replace('־', '-').replace('״', '"').replace('׳', "'")
    return re.sub(r'\s+', ' ', s).strip()

def esc(s):
    return s.replace('\\', '\\\\').replace('"', '\\"')

def read_snapshot(path):
    rows = []
    with open(path, encoding='utf-8') as f:
        lines = [l for l in f if not l.startswith('#')]
    for r in csv.DictReader(lines, delimiter='\t'):
        fams = [t.strip() for t in (r['family'] or '').split(',') if t.strip()]
        rows.append((int(r['sheet_row']), r['name_he'] or '', r['id'] or '', fams))
    return rows

def match(rows, g):
    """sheet rows -> composition URIs by Hebrew label; returns (members, report)."""
    by_he, works = {}, {}
    for w in g.subjects(RDF.type, MDR.Hibbur):
        he = [str(l) for l in g.objects(w, RDFS.label) if isinstance(l, Literal) and l.language == 'he']
        ident = next((str(o) for o in g.objects(w, URIRef('http://purl.org/dc/terms/identifier'))), '')
        works[w] = (he[0] if he else '', ident)
        for h in he: by_he.setdefault(norm_he(h), []).append(w)
    members, rep = OrderedDict(), {'unmatched_rows': [], 'id_differs': [], 'unknown_family': set()}
    for row, name, ident, fams in rows:
        if not name and not ident: continue                       # empty rows are skipped, as in generate_ttl.py
        cands = by_he.get(norm_he(name), [])
        if len(cands) != 1:
            rep['unmatched_rows'].append((row, name, ident, len(cands))); continue
        w = cands[0]
        if works[w][1] != ident: rep['id_differs'].append((row, name, ident, works[w][1], w))
        keys = []
        for t in fams:
            if t not in FAMILIES: rep['unknown_family'].add(t); continue
            k = FAMILIES[t][0]
            if k not in keys: keys.append(k)
        members[w] = keys
    rep['works_without_row'] = sorted(str(w) for w in works if w not in members)
    return members, rep

def family_blocks(used):
    labels = {}
    for loc, en, he in FAMILIES.values(): labels.setdefault(loc, (en, he))
    for loc, (en, he, parent, _) in SUBFAMILIES.items(): labels[loc] = (en, he)
    top = [k for k in EXISTING if k in used] + sorted(k for k in used if k not in EXISTING and k not in SUBFAMILIES)
    order = []
    for k in top:                                                  # each sub-family right after its parent
        order.append(k); order.extend(c for c, v in SUBFAMILIES.items() if v[2] == k and c in used)
    def block(k):
        lab = f'    rdfs:label "{esc(labels[k][0])}"@en, "{esc(labels[k][1])}"@he'
        if k in SUBFAMILIES: return f'mdr:Mishpacha_{k} a mdr:Mishpacha ;\n{lab} ;\n    mdr:subFamilyOf mdr:Mishpacha_{SUBFAMILIES[k][2]} .\n'
        return f'mdr:Mishpacha_{k} a mdr:Mishpacha ;\n{lab} .\n'
    return [block(k) for k in order]

def add_subfamilies(members):
    """Append each sub-family to its members' family lists (after the sheet's families)."""
    by_local = {str(w)[len(OLD_NS):]: w for w in members}
    for k, (en, he, parent, ms) in SUBFAMILIES.items():
        for m in ms:
            w = by_local[m]                                         # KeyError = a member has no sheet row
            assert parent in members[w], f'{m} is not in the parent family {parent}'
            if k not in members[w]: members[w].append(k)
    return members

def patch_structured(text, members):
    """Rewrite the Families section and the memberOfFamily lines of every Hibbur block (generator style)."""
    used = {k for ks in members.values() for k in ks}
    head = '### Families (Mishpacha) ###\n'
    a = text.index(head) + len(head)
    b = text.index('\n\n###################################################################\n# Compositions', a)
    text = text[:a] + '\n' + '\n'.join(family_blocks(used)) + text[b:]
    by_local = {str(w)[len(OLD_NS):]: ks for w, ks in members.items()}
    out, cur, skipping = [], None, False
    for line in text.split('\n'):
        m = re.match(r'^mdr:(Hibbur_\S+) a mdr:Hibbur ;$', line)
        if m: cur = m.group(1)
        elif line == '': cur = None
        if cur:
            if line.startswith('    mdr:memberOfFamily'):
                skipping = not line.rstrip().endswith(';')        # multi-line form continues until ' ;'
                continue
            if skipping:
                skipping = not line.rstrip().endswith(';'); continue
            out.append(line)
            if line.startswith('    mdr:attestationStatus ') and by_local.get(cur):
                ks = by_local[cur]
                if len(ks) == 1: out.append(f'    mdr:memberOfFamily mdr:Mishpacha_{ks[0]} ;')
                else:
                    out.append('    mdr:memberOfFamily')
                    out.extend(f'        mdr:Mishpacha_{k} ,' for k in ks[:-1])
                    out.append(f'        mdr:Mishpacha_{ks[-1]} ;')
        else:
            out.append(line)
    return '\n'.join(out), used

def csv_bytes(rows):
    import io
    buf = io.StringIO(); csv.writer(buf).writerows(rows)          # csv module default: CRLF, minimal quoting
    return buf.getvalue().encode('utf-8')

def update_csvs(P, g):
    """works.csv 'families' column, families.csv, and the family rows of triples.csv (layout kept as before)."""
    out = {}
    fam_nodes = sorted(g.subjects(RDF.type, MDR.Mishpacha), key=str)
    members = {}
    for w, f in g.subject_objects(MDR.memberOfFamily): members.setdefault(f, []).append(w)
    wfam = {}
    for w, f in g.subject_objects(MDR.memberOfFamily): wfam.setdefault(str(w), []).append(str(f))
    # works.csv: only the 'families' column changes
    with open(P / 'csv/works.csv', encoding='utf-8', newline='') as fh: rows = list(csv.reader(fh))
    i = rows[0].index('families')
    for r in rows[1:]: r[i] = ' | '.join(sorted(wfam.get(r[0], [])))
    out['csv/works.csv'] = csv_bytes(rows)
    # families.csv
    rows = [['uri', 'qname', 'label_en', 'label_he', 'member_uris', 'member_count', 'parent_family_uri']]
    for f in fam_nodes:
        en = next((str(l) for l in g.objects(f, RDFS.label) if l.language == 'en'), '')
        he = next((str(l) for l in g.objects(f, RDFS.label) if l.language == 'he'), '')
        ms = sorted(str(m) for m in members.get(f, []))
        parent = next((str(o) for o in g.objects(f, MDR.subFamilyOf)), '')
        rows.append([str(f), 'mdr:' + str(f)[len(OLD_NS):], en, he, ' | '.join(ms), str(len(ms)), parent])
    out['csv/families.csv'] = csv_bytes(rows)
    out['csv/triples.csv'] = triples_csv(P, g)
    return out

def triples_csv(P, g):
    """triples.csv: IRI-subject rows sorted by (s, p, o), then the blank-node-subject rows unchanged.
    IRI-subject rows with an IRI or literal object are regenerated from the graph; rows whose object is a blank node
    keep their existing blank-node labels."""
    from rdflib import BNode
    with open(P / 'csv/triples.csv', encoding='utf-8', newline='') as fh: rows = list(csv.reader(fh))
    head, body = rows[0], rows[1:]
    keep = [r for r in body if r[1] == 'IRI' and r[4] == 'blank_node']
    bnode_rows = [r for r in body if r[1] != 'IRI']
    new = []
    for s_, p_, o_ in g:
        if isinstance(s_, BNode) or isinstance(o_, BNode): continue
        if isinstance(o_, Literal):
            new.append([str(s_), 'IRI', str(p_), str(o_), 'literal', o_.language or '', str(o_.datatype) if o_.datatype else ''])
        else: new.append([str(s_), 'IRI', str(p_), str(o_), 'IRI', '', ''])
    iri = sorted(keep + new, key=lambda r: (r[0], r[2], r[3]))
    return csv_bytes([head] + iri + bnode_rows)

PFX = {'mdr': OLD_NS, 'rdf': str(RDF), 'rdfs': str(RDFS), 'owl': 'http://www.w3.org/2002/07/owl#',
       'skos': 'http://www.w3.org/2004/02/skos/core#', 'dcterms': 'http://purl.org/dc/terms/',
       'xsd': 'http://www.w3.org/2001/XMLSchema#', 'bf': 'http://id.loc.gov/ontologies/bibframe/'}

def fmt(t):
    """A term as the portal's DATA.triples writes it (checked against the build of 2026-12-01: identical)."""
    from rdflib import BNode
    if isinstance(t, BNode): return '[ ... ]'
    if isinstance(t, Literal):
        return '"' + str(t) + '"' + ('@' + t.language if t.language else '') + ('^^' + fmt(t.datatype) if t.datatype else '')
    u = str(t)
    for k, v in PFX.items():
        if u.startswith(v) and '/' not in u[len(v):]: return k + ':' + u[len(v):]
    return u

def sync_triples(old, g):
    """Bring DATA.triples in line with the graph's IRI-subject triples, keeping the existing order: a changed literal
    replaces the old one in place; a new triple goes into its subject's block (by predicate, then object); a new subject
    goes before the first subject that sorts after it. Rows with a blank-node subject are left as they are."""
    from collections import Counter
    from rdflib import BNode
    want = Counter(tuple(fmt(x) for x in t) for t in g if not isinstance(t[0], BNode))
    have = Counter(tuple(t) for t in old if ':' in t[0])
    add = list((want - have).elements()); drop = have - want
    lang = lambda o: o.rsplit('@', 1)[-1] if o.startswith('"') and '@' in o else ''
    out = []
    for t in old:
        k = tuple(t)
        if ':' in t[0] and drop[k] > 0:
            drop[k] -= 1
            m = next((n for n in add if n[0] == k[0] and n[1] == k[1] and lang(n[2]) == lang(k[2])), None)
            if m: add.remove(m); out.append(list(m))
            continue
        out.append(t)
    for n in sorted(add, key=lambda n: (n[0].lower(), n[1].lower(), n[2].lower())):
        rows = [i for i, t in enumerate(out) if t[0] == n[0]]
        if rows:
            pos = next((i for i in rows if (out[i][1].lower(), out[i][2].lower()) > (n[1].lower(), n[2].lower())), rows[-1] + 1)
        else:
            pos = next((i for i, t in enumerate(out) if ':' in t[0] and t[0].lower() > n[0].lower()), len(out))
        out.insert(pos, list(n))
    assert Counter(tuple(t) for t in out if ':' in t[0]) == want, 'DATA.triples does not match the graph'
    return out

PORTALS = ['index.html', 'midrash_rdf_academic_portal_V5.html', 'midrash_rdf_academic_portal_V5_bilingual_reviewed.html']

def portal_html(P, g, members):
    """Patch the family layer of the portal's embedded DATA (nodes, works, edges, triples, predicates, stats, layout)
    and the triple count in its static text; everything else in DATA is left untouched."""
    import json
    html = (P / PORTALS[0]).read_text(encoding='utf-8')
    i = html.index('const DATA'); st = html.index('{', i)
    D, end = json.JSONDecoder().raw_decode(html[st:])
    n_triples_old = D['stats']['triples']
    q = lambda u: 'mdr:' + str(u)[len(OLD_NS):]
    nid = lambda u: 'mdr_' + str(u)[len(OLD_NS):]
    lab = lambda u, lang: next((str(l) for l in g.objects(u, RDFS.label) if l.language == lang), '')
    fam_nodes = list(g.subjects(RDF.type, MDR.Mishpacha))
    order = {k: n for n, k in enumerate(EXISTING)}
    fam_nodes.sort(key=lambda f: (order.get(str(f)[len(OLD_NS) + 10:], 99), str(f)))
    count = {}
    for w, ks in members.items():
        for k in ks: count[k] = count.get(k, 0) + 1
    fam_json = []
    for f in fam_nodes:
        en, he = lab(f, 'en'), lab(f, 'he')
        fam_json.append({'id': nid(f), 'qname': q(f), 'uri': str(f), 'label': en or he, 'labelHe': he, 'labelEn': en,
                         'labelsHe': [he] if he else [], 'labelsEn': [en] if en else [], 'comment': '', 'kind': 'family',
                         'memberCount': count.get(str(f)[len(OLD_NS) + 10:], 0)})
        par = next((o for o in g.objects(f, MDR.subFamilyOf)), None)
        if par is not None: fam_json[-1]['parentFamily'] = nid(par)
    D['nodes'] = fam_json + [n for n in D['nodes'] if n.get('kind') != 'family']
    by_uri = {str(w): ks for w, ks in members.items()}
    fam_uri = lambda k: OLD_NS + 'Mishpacha_' + k
    for w in D['works']:
        ks = by_uri.get(w['uri'], [])
        us = [URIRef(fam_uri(k)) for k in ks]
        w['familyIds'] = [nid(u) for u in us]; w['familyQnames'] = [q(u) for u in us]
        w['familyLabels'] = [lab(u, 'en') for u in us]; w['familyLabelsHe'] = [lab(u, 'he') for u in us]
        w['familyId'] = w['familyIds'][0] if us else ''
        w['familyQname'] = ' '.join(w['familyQnames']); w['familyLabel'] = ' · '.join(w['familyLabels'])
        w['familyLabelHe'] = ' · '.join(w['familyLabelsHe'])
        at = [t for t in w.get('allTriples', []) if t[0] != 'mdr:memberOfFamily'] + [['mdr:memberOfFamily', x] for x in w['familyQnames']]
        w['allTriples'] = sorted(at)
    D['edges'] = [e for e in D['edges'] if e.get('rel') != 'memberOfFamily'] + [
        {'source': w['id'], 'target': fid, 'label': 'memberOfFamily', 'rel': 'memberOfFamily', 'status': 'neutral', 'meta': {}}
        for w in D['works'] for fid in w['familyIds']]
    D['triples'] = sync_triples(D['triples'], g)
    pc = {}
    for t in D['triples']: pc[t[1]] = pc.get(t[1], 0) + 1
    for p in D['predicates']:
        if p['predicate'] in pc: p['count'] = pc[p['predicate']]
    for pred in sorted(set(pc) - {p['predicate'] for p in D['predicates']}): D['predicates'].append({'predicate': pred, 'count': pc[pred]})
    D['predicates'].sort(key=lambda p: -p['count'])
    D['stats']['triples'] = len(D['triples']); D['stats']['families'] = len(fam_nodes)
    lay = D['layout']['nodes']; H = D['layout'].get('height') or 900
    for k in [k for k in lay if k.startswith('mdr_Mishpacha_')]: del lay[k]
    for n, f in enumerate(fam_json):                                    # legacy column layout: families at x=135
        lay[f['id']] = {'x': 135, 'y': round(120 + n * (H - 240) / max(len(fam_json) - 1, 1))}
    data_js = json.dumps(D, ensure_ascii=False, separators=(',', ':'))
    before, after = html[:st], html[st + end:]
    old_n, new_n = f'{n_triples_old:,}', f'{len(D["triples"]):,}'
    if old_n != new_n:
        before, after = before.replace(old_n, new_n), after.replace(old_n, new_n)
    import re as _re
    fam_stat = _re.compile(r'<strong>\d+</strong><span>משפחות טקסטואליות מפורשות</span>')
    rep = f'<strong>{len(fam_nodes)}</strong><span>משפחות טקסטואליות מפורשות</span>'
    before, after = fam_stat.sub(rep, before), fam_stat.sub(rep, after)
    return (before + data_js + after).encode('utf-8'), len(D['triples'])

def write_bytes(path, data, dry):
    path = Path(path)
    old = path.read_bytes() if path.exists() else None
    if old == data: return False
    if not dry: path.write_bytes(data)
    return True

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--package', default='.')
    ap.add_argument('--snapshot', default='tools/sheet-families-2026-12-01.tsv')
    ap.add_argument('--namespace-clone', default=None)
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    P = Path(a.package)
    rows = read_snapshot(P / a.snapshot)
    struct_path = P / 'rdf/midrash-v5.ttl'
    text = struct_path.read_text(encoding='utf-8')
    g0 = Graph(); g0.parse(data=text, format='turtle')
    members, rep = match(rows, g0)
    members = add_subfamilies(members)
    new_text, used = patch_structured(text, members)

    g = Graph(); g.parse(data=new_text, format='turtle')          # must parse
    # the ontology file is the ontology section of the structured file (checked: byte-identical for the 2026-12-01 build)
    onto = Graph(); onto.parse(data=new_text[:new_text.index(ONTO_END)], format='turtle')
    # sanity: only family statements changed (the structured file's ontology section is edited by hand, not here)
    fam_pred = MDR.memberOfFamily
    def non_family(gr):
        fams = set(gr.subjects(RDF.type, MDR.Mishpacha))
        out = Graph()
        for t in gr:
            if t[1] != fam_pred and t[0] not in fams: out.add(t)
        return out
    assert isomorphic(non_family(g0), non_family(g)), 'a non-family statement changed'
    changed = []
    if write_bytes(struct_path, new_text.encode('utf-8'), a.dry_run): changed.append(struct_path)
    onto_bytes = onto.serialize(format='turtle', encoding='utf-8')
    if write_bytes(P / 'rdf/midrash-v5-ontology.ttl', onto_bytes, a.dry_run): changed.append(P / 'rdf/midrash-v5-ontology.ttl')

    data = Graph()
    for p, n in g.namespaces(): data.bind(p, n)
    for t in g:
        if t not in onto: data.add(t)
    outs = {
        'rdf/midrash-v5-data.ttl': data.serialize(format='turtle', encoding='utf-8'),
        'rdf/midrash-v5.nt': g.serialize(format='nt', encoding='utf-8'),
        'rdf/midrash-v5.rdf': g.serialize(format='xml', encoding='utf-8'),
        'rdf/midrash-v5.jsonld': g.serialize(format='json-ld', auto_compact=True, encoding='utf-8'),
    }
    ds = Dataset()
    for p, n in g.namespaces(): ds.bind(p, n)
    gd = ds.graph(URIRef(GRAPH_BASE + ':data')); go = ds.graph(URIRef(GRAPH_BASE + ':ontology'))
    for t in data: gd.add(t)
    for t in onto: go.add(t)
    outs['rdf/midrash-v5.nq'] = ds.serialize(format='nquads', encoding='utf-8')
    outs['rdf/midrash-v5.trig'] = ds.serialize(format='trig', encoding='utf-8')
    outs.update(update_csvs(P, g))
    portal, n_portal = portal_html(P, g, members)
    assert n_portal == len(g), f'portal DATA has {n_portal} triples, graph has {len(g)}'
    for name in PORTALS: outs[name] = portal
    for rel, b in outs.items():
        if write_bytes(P / rel, b, a.dry_run): changed.append(P / rel)

    # deposit = v5 files with the namespace string replaced (how the deposit was made)
    mig = lambda b: b.replace(OLD_NS.encode(), NEW_NS.encode())
    dep = {'zenodo-deposit-v1/midrash-rdf-v1.ttl': mig(new_text.encode('utf-8')),
           'zenodo-deposit-v1/midrash-data-v1.ttl': mig(outs['rdf/midrash-v5-data.ttl']),
           'zenodo-deposit-v1/midrash-ontology-v1.ttl': mig(onto_bytes)}
    targets = [P / 'midrash-rdf-repo/rdf'] + ([Path(a.namespace_clone) / 'rdf'] if a.namespace_clone else [])
    for rel, b in dep.items():
        if write_bytes(P / rel, b, a.dry_run): changed.append(P / rel)
        for t in targets:
            if write_bytes(t / Path(rel).name, b, a.dry_run): changed.append(t / Path(rel).name)
    for t in targets:                                                # ns.ttl, served at the namespace, = the ontology
        if write_bytes(t.parent / 'ns.ttl', dep['zenodo-deposit-v1/midrash-ontology-v1.ttl'], a.dry_run): changed.append(t.parent / 'ns.ttl')

    # report
    fam_count = {}
    for w, ks in members.items():
        for k in ks: fam_count[k] = fam_count.get(k, 0) + 1
    print(f'triples: {len(g0)} -> {len(g)}; families: {len(set(g0.subjects(RDF.type, MDR.Mishpacha)))} -> {len(used)}; '
          f'memberOfFamily: {len(list(g0.triples((None, fam_pred, None))))} -> {len(list(g.triples((None, fam_pred, None))))}; '
          f'compositions in a family: {sum(1 for ks in members.values() if ks)}')
    for k in sorted(fam_count, key=lambda k: (-fam_count[k], k)): print(f'  Mishpacha_{k}: {fam_count[k]}')
    print('sub-families:', {k: (v[2], v[3]) for k, v in SUBFAMILIES.items()})
    print('families in the sheet with no matched composition:', sorted({FAMILIES[t][0] for t in FAMILIES} - used))
    print('unmatched sheet rows:', rep['unmatched_rows'])
    print('compositions with no sheet row:', rep['works_without_row'])
    print('unknown family names:', sorted(rep['unknown_family']))
    print(f'sheet ID differs from dcterms:identifier ({len(rep["id_differs"])}):')
    for r in rep['id_differs']: print(f'  row {r[0]} {r[1]}: sheet {r[2]} / data {r[3]} ({str(r[4])[len(OLD_NS):]})')
    print(('would change' if a.dry_run else 'changed') + f' {len(changed)} files:'); [print('  ', c) for c in changed]

if __name__ == '__main__':
    main()

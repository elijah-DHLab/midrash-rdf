#!/usr/bin/env python3
"""Rename two terms in human-readable text (decided 2026-12-01, notes D23):
    catalog  -> inventory        (Hebrew stays מאגר; the stray Hebrew "קטלוג(י)" forms become מאגר)
    subject  -> referenced text  (Hebrew נושא -> טקסט נדרש, draft)

Identifiers never change: URIs (mdr:Catalog, mdr:inCatalog, mdr:hasCatalogEntry, mdr:Catalog_*, bf:subject, ...),
CSV file and column names, JSON keys, code identifiers, SPARQL variables, CSS classes. "Subject" in the RDF sense
(the subject of a triple) and DCAT's "dataset catalog" are other ideas and stay.
The portal's embedded DATA is not touched here (its triples come from the RDF, via update_families.py).

Usage: python3 tools/rename_terms_2026_12_01.py [--dry-run] FILE...
"""
import re, sys

PROTECT = [
    r'\b(?:mdr|dcat|bf|dcterms):\w+', r'https?://[^\s"\'<>)\]]+', r'\b\w+(?:Catalog|Subject)\w*', r'\b(?:catalog|subject)[A-Z_]\w*',
    r'\bCatalog_\w+', r'\b(?:catalogs?|subjects?)\.(?:csv|json)\b', r'\?\w+',
    r'[\'"`](?:catalogs?|subjects?|concepts?)[\'"`]', r'\.(?:catalogs?|subjects?)\b', r'\b(?:catalogs?|subject):(?=[\[\'"\w{])',
    r'\bnode catalog\b', r'"catalog_\w+', r'issue_type[^,]*',
    r'[Dd]ataset catalogs?\b', r'[Dd]ata catalogs?\b', r'Catalog metadata', r'Townsend catalogue', r'library catalog\w*',
    r'\bcatalogu\w*', r'\bcataloging\b', r'\bcataloged\b',
    # the RDF sense of "subject" (the subject of a triple)
    r"\['s','Subject'\]", r'Example subject', r'Subject label', r'subject, predicate', r'subject–predicate', r'subject-predicate',
    r'\bsubject of (?:a|the|each) triple', r'triple(?:\'s)? subject', r'\bsubject (?:URI|IRI|column|node of)\b',
    r'<th>[Ss]ubject</th>', r'\bs = subject\b',
    # other ideas: the idiom "subject to"; DataCite's subject keywords; class names written as domain -> range
    r'\b[Ss]ubject to\b', r"LoC's own catalog", r'Subject\s*(?:→|->|&rarr;)\s*Predicate', r'hasInstance, subject\b', r'</?subjects?\b[^>]*>', r'(?:IndexEntry|inCatalog) ?(?:→|->|&rarr;) ?Catalog\b',
]
COMPOUND = r'(links?|relations?|concepts?|filters?|tree|navigation|nodes?|sets?|headings?|column|scheme|terms?)'
RULES = [
    (r'\b([Aa]) ([Cc])atalog\b', lambda m: ('An' if m.group(1) == 'A' else 'an') + ' ' + ('I' if m.group(2) == 'C' else 'i') + 'nventory'),
    (r'\b([Rr]abbinic) text subject(s?)\b', lambda m: m.group(1) + ' referenced text' + m.group(2)),
    (r'\b([Ss])ubject-(?=[a-z])', lambda m: ('R' if m.group(1) == 'S' else 'r') + 'eferenced-text '),
    (r'\bCatalogs\b', 'Inventories'), (r'\bcatalogs\b', 'inventories'), (r'\bCATALOGS\b', 'INVENTORIES'),
    (r'\bCatalog\b', 'Inventory'), (r'\bcatalog\b', 'inventory'),
    (r'\bSubjects (?=' + COMPOUND + r'\b)', 'Referenced-text '), (r'\bsubjects (?=' + COMPOUND + r'\b)', 'referenced-text '),
    (r'\bSubject (?=' + COMPOUND + r'\b)', 'Referenced-text '), (r'\bsubject (?=' + COMPOUND + r'\b)', 'referenced-text '),
    (r'\b([Aa]) subject\b', lambda m: m.group(1) + ' referenced text'),
    (r'\bSubjects\b', 'Referenced texts'), (r'\bsubjects\b', 'referenced texts'),
    (r'\bSubject\b', 'Referenced text'), (r'\bsubject\b', 'referenced text'),
]
HE = '֐-׿'
HE_RULES = [
    ('מאגר/מקור קטלוגי', 'מאגר'), ('יחס הכיסוי הקטלוגי הרב־מקומי', 'יחס הכיסוי הרב־מקומי במאגרים'),
    ('מקור קטלוגי', 'מאגר'), ('מכיסוי קטלוגי', 'מכיסוי במאגרים'), ('הכיסוי הקטלוגי', 'הכיסוי במאגרים'),
    ('רשומת קטלוג', 'רשומת מאגר'),
]
HE_WORDS = [('הנושאים', 'הטקסטים הנדרשים'), ('ונושאים', 'וטקסטים נדרשים'), ('נושאים', 'טקסטים נדרשים'),
            ('הנושא', 'הטקסט הנדרש'), ('ונושא', 'וטקסט נדרש'), ('נושא', 'טקסט נדרש')]

def rename(text):
    keep = []
    def stash(m): keep.append(m.group(0)); return f'\x00{len(keep) - 1}\x00'
    for p in PROTECT: text = re.sub(p, stash, text)
    for p, r in RULES: text = re.sub(p, r, text)
    for a, b in HE_RULES: text = text.replace(a, b)
    for a, b in HE_WORDS: text = re.sub(f'(?<![{HE}]){a}(?![{HE}])', b, text)
    while '\x00' in text: text = re.sub(r'\x00(\d+)\x00', lambda m: keep[int(m.group(1))], text)
    return text

def process(path, dry):
    s = open(path, encoding='utf-8').read()
    if 'const DATA' in s:                                  # portal: leave the embedded DATA line alone
        i = s.index('const DATA'); j = s.index('\n', i)
        new = rename(s[:i]) + s[i:j] + rename(s[j:])
    else:
        new = rename(s)
    if new != s:
        a, b = s.split('\n'), new.split('\n')
        n = sum(1 for x, y in zip(a, b) if x != y)
        print(f'== {path}: {n} lines')
        if dry:
            for x, y in zip(a, b):
                if x != y:
                    for w in re.finditer(r'.{0,50}(?:[Ii]nventor\w*|[Rr]eferenced[ -]texts?|טקסט\S* \S*נדרש\S*|מאגר\S*).{0,30}', y):
                        print('   ', w.group(0)[:150])
        else:
            open(path, 'w', encoding='utf-8').write(new)

if __name__ == '__main__':
    dry = '--dry-run' in sys.argv
    for f in [a for a in sys.argv[1:] if a != '--dry-run']: process(f, dry)

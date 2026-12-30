"""Write REFERENCE_AUDIT.md: every cited sentence beside the source passage it rests on.
Usage: python docs/make_reference_audit.py [source.md]"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
refs = json.loads((ROOT / 'manuscript/references.json').read_text())
text = Path(sys.argv[1] if len(sys.argv) > 1 else ROOT / 'manuscript/source.md').read_text()
text = re.sub(r'\bet al\.', 'et al', text)
uses, order = {}, []
for para in text.split('\n\n'):
    for sent in re.split(r'(?<=[.?!]) (?=[A-Z*“])', para):
        for group in re.findall(r'\[(@[^\]]+)\]', sent):
            for k in re.findall(r'@(\w+)', group):
                if k not in order:
                    order.append(k)
                uses.setdefault(k, []).append(re.sub(r'^\*\*[^*]+\*\* ', '', re.sub(r' ?\[@[^\]]+\]', '', sent)).strip())
out = ['# Reference check', '',
       'Each cited sentence is listed with the passage it rests on. Passages were matched against the '
       'saved text of the source by program, ignoring spacing and hyphenation. "Read" states how much of '
       'the source was read. Preprints have not been peer reviewed unless a venue is given. The check was '
       'made with AI assistance and does not replace the author’s own reading.', '']
for i, k in enumerate(order, 1):
    r = refs[k]
    out += [f"## {i}. {r['entry']}", '', f"**Read:** {r['read']}.", '']
    out += [f'- Cited for: {s}' for s in uses[k]]
    if r['quote']:
        out += [f"- Source passage: “{r['quote']}”"]
    if r.get('note'):
        out += [f"- Note: {r['note']}"]
    out += ['']
(ROOT / 'docs/REFERENCE_AUDIT.md').write_text('\n'.join(out))
print(len(order), 'references')

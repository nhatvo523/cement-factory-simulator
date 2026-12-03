
import argparse, json, re, unicodedata
from pathlib import Path
parser = argparse.ArgumentParser(description='Resolve index entries from a rendered report text file.')
parser.add_argument('output', type=Path)
q = parser.parse_args().output
entries=json.loads((q/'entries.json').read_text(encoding='utf8'))
pages=(q/'report.txt').read_text(encoding='utf8').split('\f')
def norm(s):
 return re.sub(r'\s+', '',unicodedata.normalize('NFC',s)).casefold().replace('–','-').replace('−','-')
result={}
for item in entries:
 found=[i for i,p in enumerate(pages,1) if i>4 and norm(item) in norm(p)]
 if not found:
  key=' '.join(item.split()[:5])
  found=[i for i,p in enumerate(pages,1) if i>4 and norm(key) in norm(p)]
 if found: result[item]=found[0]
 else: raise SystemExit(f'Unmatched document index entry: {item}')
print('Matched',len(result),'of',len(entries))
(q/'pages.json').write_text(json.dumps(result,ensure_ascii=False),encoding='utf8')

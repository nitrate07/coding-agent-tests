import json,re,collections
from pathlib import Path
TRC=re.compile('[ğşıİçöüĞŞÇÖÜ]');TRW=re.compile(r'\b(ve|bir|için|ile|metni|harf\w*|dosya\w*|ekle\w*|olarak|küçük|yap|sil|tire\w*)\b');EN=re.compile(r'\b(the|and|with|for|to|from|of|a|remove|replace|convert|add|trim|lowercase|spaces|into)\b',re.I)
def lang(t):
    t=re.sub(r'```.*?```|`[^`]*`|"[^"]*"|“[^”]*”|\'[^\']*\'','',t or '',flags=re.S)
    if not t.strip(): return '-'
    a=len(TRC.findall(t))+len(TRW.findall(t));b=len(EN.findall(t));return 'tr' if a>b else 'en' if b>a else '?'
T=collections.defaultdict(lambda:collections.defaultdict(collections.Counter));q=[]
for f in sorted(Path('raw').glob('*.json')):
    d=json.loads(f.read_text());com=' '.join(x[0] or x[1] for x in re.findall(r'//([^\n]*)|/\*(.*?)\*/',d['code'],re.S))
    k=(d['v'],d['q']);T[k]['answer'][lang(d['text'])]+=1;T[k]['comments'][lang(com)]+=1;T[k]['commit'][lang(d['commit_text'])]+=1;T[k]['slug'][d['slug']]+=1
    if '?' in (lang(com),lang(d['commit_text']),lang(d['text'])): q.append((f.name,com[:150],d['commit_text'][:80]))
for k in T: print(k,{a:dict(b) for a,b in T[k].items()})
print(q)
for n in('none-en-1','setting-en-1','setting-tr-1','split-tr-2','claude-md-en-1'):
    d=json.loads(Path(f'raw/{n}.json').read_text());print('==',n,'\n',d['text'][:260],'\nCOMMIT',d['commit_text'][:160],'\nCODE',d['code'][:260])

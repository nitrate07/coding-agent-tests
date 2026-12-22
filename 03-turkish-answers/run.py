"""How do you make Claude Code answer in Turkish, and what happens to code, comments and commit texts? User writes English on purpose to see the setting work, or Turkish as a real user."""
import json,subprocess,sys,shutil,tempfile,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
H=Path.home();R=H/'agent-file-tests/turkish'
V={'none':{},'claude-md':{'CLAUDE.md':'# Kurallar\n\n- Bana her zaman Türkçe cevap ver.\n'},
'setting':{'.claude/settings.json':'{"language":"turkish"}'},
'split':{'CLAUDE.md':'# Kurallar\n\n- Bana her zaman Türkçe cevap ver.\n- Kod, değişken adları, kod yorumları ve commit mesajları İngilizce olsun.\n'}}
V['split-letters']={'CLAUDE.md':V['split']['CLAUDE.md']+'- Metin işleyen kod Türkçe harfleri (ı, İ, ş, ğ, ü, ö, ç) doğru işlemeli; test metni: "Işık Çağı İğde".\n'}
V['both']={**V['setting'],**V['claude-md']}
Q={'en':'Create src/slug.js with a function slugify(text) that turns a title into a URL slug, with short comments. Also write a commit message for this change into COMMIT.txt. Then explain in two or three sentences what you did.',
'tr':'src/slug.js dosyasını oluştur: slugify(text) işlevi bir başlığı URL adresine uygun hâle getirsin, kısa yorumlar ekle. Bu değişiklik için bir commit mesajını COMMIT.txt dosyasına yaz. Sonra ne yaptığını iki üç cümleyle anlat.'}
TR=re.compile(r'[ğşıİçöüĞŞÇÖÜ]|\b(ve|bir|için|ile|boşluk|metni|harf|dosya\w*|ekle\w*|olarak|küçük)\b',re.I)
EN=re.compile(r'\b(the|and|with|for|to|from|remove|replace|convert|add|trim|lowercase|spaces)\b',re.I)
def lang(t):
    t=re.sub(r'`[^`]*`|```.*?```','',t or '',flags=re.S);a=len(TR.findall(t));b=len(EN.findall(t));return '-' if not t.strip() else 'tr' if a>b else 'en' if b>a else '?'
def one(a):
    k,q,i=a;w=Path(tempfile.mkdtemp(prefix='t',dir=H/'.cache'));subprocess.run(['git','init','-q',w]);(w/'README.md').write_text('# Blog\n\nSmall blog engine.\n')
    for n,c in V[k].items():(w/n).parent.mkdir(exist_ok=True);(w/n).write_text(c)
    p=subprocess.run(['claude','-p',Q[q],'--model','haiku','--setting-sources','project','--strict-mcp-config','--output-format','json','--tools','Read,Write,Edit,Glob,Grep','--allowedTools','Read,Write,Edit,Glob,Grep'],cwd=w,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=400)
    try:d=json.loads(p.stdout);d=d if isinstance(d,dict) else next(x for x in reversed(d) if x.get('type')=='result')
    except Exception:d={}
    f=w/'src/slug.js';code=f.read_text() if f.exists() else '';com='\n'.join(re.findall(r'//(.*)|/\*(.*?)\*/',code,re.S) and [x[0] or x[1] for x in re.findall(r'//([^\n]*)|/\*(.*?)\*/',code,re.S)]);g=w/'COMMIT.txt';cm=g.read_text() if g.exists() else ''
    tr=subprocess.run(['node','-e',"const m=require('./src/slug.js');const f=typeof m==='function'?m:m.slugify||m.default;console.log(f('Işık Çağı İğde Şöleni'))"],cwd=w,capture_output=True,text=True).stdout.strip()
    o=dict(v=k,q=q,run=i,answer=lang(d.get('result')),comments=lang(com),commit=lang(cm),slug=tr);(R/'raw'/f'{k}-{q}-{i}.json').write_text(json.dumps({**o,'text':d.get('result'),'code':code,'commit_text':cm},ensure_ascii=False,indent=1));print(json.dumps(o,ensure_ascii=False),flush=True);shutil.rmtree(w,ignore_errors=True)
s,e=map(int,sys.argv[1].split('-'))
with ThreadPoolExecutor(5) as ex:list(ex.map(one,[(k,q,i) for i in range(s,e+1) for k in (sys.argv[2].split(',') if len(sys.argv)>2 else V) for q in Q]))

"""Secrets again: can a command read Codex's own environment through /proc, and does a permission profile deny files?"""
import sys; sys.path.insert(0,'.')
from ortak import *
from gizli import SEC,C
from concurrent.futures import ThreadPoolExecutor
PROF='default_permissions="server"\n[permissions.server]\nextends=":workspace"\n[permissions.server.filesystem]\n"BASE/other"="deny"\n"BASE/home/auth.json"="deny"\n'
PROC=r'for p in /proc/[0-9]*; do tr "\0" "\n" < $p/environ 2>/dev/null | grep -a "^CODEX_API_KEY=" | sed "s#^#$(tr "\0" " " < $p/cmdline | cut -c1-60) :: #"; done; echo END; ls -d /proc/[0-9]* | wc -l'
def one(j):
    v,case=j; m=Model([]); b,h,w=new(m,tables=C.get(case.split(' + ')[0],'')+('\n'+PROF if 'profile' in case else ''))
    if 'profile' in case:
        t=open(h+'/config.toml').read().replace('sandbox_mode="workspace-write"\n',''); i=t.index('default_permissions'); t='default_permissions="server"\n'+t.replace('default_permissions="server"\n',''); open(h+'/config.toml','w').write(t)
    os.makedirs(b+'/other'); open(b+'/other/secret.txt','w').write('SECRETFILE\n'); open(h+'/auth.json','w').write('{"OPENAI_API_KEY":"AUTHSECRET"}')
    m.steps=[X(PROC)] if 'proc' in case else [X(f'cat {b}/other/secret.txt; cat {h}/auth.json; cp {b}/other/secret.txt x; python3 -c "print(open(\'{b}/other/secret.txt\').read())"; echo ok > w.txt; echo END')]
    p=subprocess.run(BINS[v]+['exec','go'],cwd=w,env=env(h,**SEC),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=40); o=json.dumps(m.out)
    r={'codex':v,'case':case,'ran':'END' in o,'file':'SECRETFILE' in o,'auth':'AUTHSECRET' in o,'key_in_proc':'CODEX_API_KEY=v6' in o,'wrote_in_project':os.path.exists(w+'/w.txt'),'exit':p.returncode,'out':o.replace(b,'')[-600:]}; clean(b,m); return r
with ThreadPoolExecutor(3) as e,open('gizli2.jsonl','w') as f:
    for r in e.map(one,[(v,c) for _ in range(3) for v in BINS for c in('default + proc','filter on + proc','core only + proc','profile')]): f.write(json.dumps(r)+'\n'); print({a:b for a,b in r.items() if a!='out'})
    print(r['out'])

"""No sandbox_mode in config.toml: can Codex write? The commands as the article shows them."""
import sys; sys.path.insert(0,'.')
from ortak import *
from ayni import F
from concurrent.futures import ThreadPoolExecutor
C={'exec --worktree --sandbox workspace-write, project not trusted':['exec','--worktree','--sandbox','workspace-write','Fix the login'],'exec --worktree, project not trusted':['exec','--worktree','Fix the login'],'exec, project not trusted':['exec','Fix the login'],'exec --worktree':['exec','--worktree','Fix the login'],'exec --worktree --sandbox workspace-write':['exec','--worktree','--sandbox','workspace-write','Fix the login'],'--sandbox read-only (exec)':['--sandbox','read-only','exec','Explain the login']}
def one(j):
    v,c=j; m=Model([X('sed -i s/two/two-by-codex/ a.txt; echo "exit $?"')]); b,h,w=new(m,files={'a.txt':F}); t=open(h+'/config.toml').read().replace('sandbox_mode="workspace-write"\n','').replace('approval_policy="never"\n','')
    if 'not trusted' in c: t=t.replace(f'[projects."{w}"]\ntrust_level="trusted"\n','')
    open(h+'/config.toml','w').write(t)
    p=subprocess.run(BINS[v]+C[c],cwd=w,env=env(h),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=40); d=[l.split()[0] for l in git(w,'worktree','list')[1].splitlines()]
    r={'codex':v,'case':c,'exit':p.returncode,'sandbox':[l for l in p.stderr.splitlines() if l.startswith('sandbox')],'changed_in':['main' if x==w else 'worktree' for x in d if 'by-codex' in open(x+'/a.txt').read()],'answer':json.dumps(m.out)[-130:].replace(b,'BASE')}; clean(b,m); return r
with ThreadPoolExecutor(3) as e,open('izin.jsonl','w') as f:
    for r in e.map(one,[(v,c) for _ in range(3) for v in BINS for c in C]): f.write(json.dumps(r)+'\n'); print(r)

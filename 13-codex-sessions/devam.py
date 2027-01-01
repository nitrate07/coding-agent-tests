"""(a) where does resume --last go? (b) bring the work of a --worktree session home, (c) codex --worktree in the terminal window"""
import sys; sys.path.insert(0,'.')
from ortak import *
from ayni import F
from concurrent.futures import ThreadPoolExecutor
def ex(v,w,h,*a): return subprocess.run(BINS[v]+['exec',*a],cwd=w,env=env(h),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=40)
def knows(m): t=json.dumps([x for x in m.last_input if x.get('role')=='user']); return [x for x in('FIRST','SECOND','THIRD') if x in t]
def resume(v):
    m=Model([X('pwd')]); b,h,w=new(m,files={'a.txt':F}); r={'codex':v,'case':'resume'}
    m.steps=[X('sed -i s/two/two-by-codex/ a.txt')]; ex(v,w,h,'--worktree','FIRST'); wt=git(w,'worktree','list')[1].splitlines()[1].split()[0]; m.steps=[X('pwd')]
    q=ex(v,w,h,'resume','--last','THIRD'); r['main folder, only a worktree session exists']=(q.returncode,knows(m),'worktrees' in json.dumps(m.out[-1:]),[l for l in q.stderr.splitlines() if 'session' in l.lower() or 'resum' in l.lower()][:3])
    q=ex(v,wt,h,'resume','--last','more'); r['inside the worktree']=(q.returncode,knows(m),'worktrees' in json.dumps(m.out[-1:]))
    q=ex(v,w,h,'resume','--last','--all','more'); r['main folder, --all']=(q.returncode,knows(m),'worktrees' in json.dumps(m.out[-1:]))
    r['remove_with_uncommitted_changes']=git(w,'worktree','remove',wt)[0]
    r['commit_in_worktree']=(git(wt,'switch','-c','login')[0],git(wt,'commit','-qam','login')[0]); r['merge']=git(w,'merge','login')[0]; r['change_in_main']='two-by-codex' in open(w+'/a.txt').read(); r['remove']=git(w,'worktree','remove',wt)[0]
    clean(b,m); return r
def two(v):
    m=Model([X('pwd')]); b,h,w=new(m,files={'a.txt':F}); r={'codex':v,'case':'two sessions in one folder'}
    i=[re.search(r'session id: (\S+)',ex(v,w,h,x).stderr) for x in('FIRST','SECOND')]; i=[x and x[1] for x in i]; r['ids']=all(i)
    q=ex(v,w,h,'resume','--last','more'); r['last']=(q.returncode,knows(m)); q=ex(v,w,h,'resume',i[0],'more'); r['by_id_of_first']=(q.returncode,knows(m)); clean(b,m); return r
def include(v):
    m=Model([X('ls -A; cat .env')]); b,h,w=new(m,files={'a.txt':F,'.gitignore':'.env\nnode_modules\n','.worktreeinclude':'.env\n'}); open(w+'/.env','w').write('K=from-main\n'); p=ex(v,w,h,'--worktree','FIRST'); o=json.dumps(m.out)
    r={'codex':v,'case':'.worktreeinclude with --worktree','exit':p.returncode,'env_copied':'K=from-main' in o}; clean(b,m); return r
def window(v):
    m=Model([X('sed -i s/two/two-by-codex/ a.txt; pwd')]); b,h,w=new(m,files={'a.txt':F}); t=Term(BINS[v]+['--worktree'],w,env(h)); r={'codex':v,'case':'codex --worktree window','ready':t.until(lambda:b'GPT-5.5' in t.buf,25)}; time.sleep(5); k=len(t.buf)
    t.key('FIRST'); time.sleep(1.5); t.key('\r'); r['done']=t.until(lambda:b'done' in t.buf[k:],20); r['ran_in_worktree']='worktrees' in json.dumps(m.out); r['main_untouched']='by-codex' not in open(w+'/a.txt').read(); t.close(); clean(b,m); return r
import re
if __name__=='__main__':
    with ThreadPoolExecutor(3) as e,open('devam.jsonl','w') as f:
        for r in e.map(lambda j:j[0](j[1]),[(g,v) for _ in range(3) for g in(resume,two,include,window) for v in BINS]): f.write(json.dumps(r)+'\n'); f.flush(); print({k:x for k,x in r.items()})

"""Worktrees: the --worktree option, and two folders made by hand. What is in the new folder, where is it, who can commit?"""
import sys; sys.path.insert(0,'.')
from ortak import *
from concurrent.futures import ThreadPoolExecutor
from ayni import F
LOOK='pwd; git rev-parse --abbrev-ref HEAD; echo "a=$(head -1 a.txt)"; ls -A | tr "\\n" " "; echo; git add a.txt; echo "add $?"; sed -i s/two/two-by-codex/ a.txt'
def flag(v):
    m=Model([X(LOOK)]); b,h,w=new(m,files={'a.txt':F,'.gitignore':'.env\nnode_modules\n'}); head=git(w,'rev-parse','HEAD')[1]
    open(w+'/.env','w').write('K=1\n'); os.makedirs(w+'/node_modules/x'); open(w+'/node_modules/x/i.js','w').write('1'); open(w+'/new.txt','w').write('untracked\n'); open(w+'/a.txt','w').write(F.replace('one','ONE-uncommitted'))
    p=subprocess.run(BINS[v]+['exec','--worktree','go'],cwd=w,env=env(h),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=60)
    r={'codex':v,'case':'--worktree','exit':p.returncode,'seen':json.dumps(m.out)[-420:].replace(b,'BASE'),'err':p.stderr.replace(b,'BASE')[-500:] if p.returncode else '','main_untouched':'two-by-codex' not in open(w+'/a.txt').read(),'worktrees':git(w,'worktree','list')[1].replace(b,'BASE'),'branches':git(w,'branch','-a')[1]}
    wl=[l.split()[0] for l in git(w,'worktree','list')[1].splitlines()][1:]; r['change_still_there']=[('two-by-codex' in open(x+'/a.txt').read()) for x in wl if os.path.exists(x+'/a.txt')]
    m.steps=[X('pwd')]; q=subprocess.run(BINS[v]+['exec','resume','--last','more'],cwd=w,env=env(h),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=40); r['resume_from_main_folder']=(q.returncode,'"go' in json.dumps(m.last_input),json.dumps(m.out[-1:]).replace(b,'BASE')[-160:])
    clean(b,m); return r
def hand(v):
    ma=Model([X('sed -i s/two/two-by-A/ a.txt; sleep 2; git add a.txt; echo "add $?"')]); b,h,w=new(ma,files={'a.txt':F,'.gitignore':'.env\n'}); open(w+'/.env','w').write('K=1\n')
    r={'codex':v,'case':'two folders by hand','add':[git(w,'worktree','add',f'../ws-{x}','-b',x)[0] for x in('login','search')]}; r['same_branch_twice']=git(w,'worktree','add','../ws-3','login')[1][-120:].replace(b,'BASE')
    r['env_copied']=os.path.exists(b+'/ws-login/.env'); mb=Model([X("sed -i s/eight/eight-by-B/ a.txt; sed -i s/two/two-by-B/ a.txt; sleep 2")]); hb=b+'/homeb'; shutil.copytree(h,hb)
    t=open(hb+'/config.toml').read().replace(str(ma.srv.server_port),str(mb.srv.server_port)); open(hb+'/config.toml','w').write(t)
    ps=[subprocess.Popen(BINS[v]+['exec','go'],cwd=b+d,env=env(x),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for x,d in((h,'/ws-login'),(hb,'/ws-search'))]
    for p in ps: p.communicate(timeout=60)
    r['exit']=[p.returncode for p in ps]; r['A_add']=json.dumps(ma.out)[-170:].replace(b,'BASE'); A,Bb=(open(b+d+'/a.txt').read() for d in('/ws-login','/ws-search')); r['separate']=('by-A' in A and 'by-B' not in A and 'by-B' in Bb and 'by-A' not in Bb and 'by-' not in open(w+'/a.txt').read())
    for x in('login','search'): git(f'{b}/ws-{x}','commit','-qam',x)
    r['merge1']=git(w,'merge','login')[0]; c=git(w,'merge','search'); r['merge2_same_line']=(c[0],c[1][-90:]); s=open(w+'/a.txt').read(); r['conflict_shows_both']='two-by-A' in s and 'two-by-B' in s and '<<<<<<<' in s; git(w,'merge','--abort')
    r['remove']=[git(w,'worktree','remove',f'../ws-{x}')[0] for x in('login','search')]
    for d in('/ws','/other'):
        os.makedirs(b+d,exist_ok=True)
    stop(hb); mb.close(); clean(b,ma); return r
if __name__=='__main__':
    n=int(sys.argv[1])
    with ThreadPoolExecutor(3) as e,open('wt.jsonl','w') as f:
        for r in e.map(lambda j:j[0](j[1]),[(g,v) for _ in range(n) for g in(flag,hand) for v in BINS]): f.write(json.dumps(r)+'\n'); f.flush(); print(json.dumps(r,indent=0) if n==1 else '.')

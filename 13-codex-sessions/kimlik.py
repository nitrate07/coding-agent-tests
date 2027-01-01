"""Two --worktree sessions, then resume from the main folder: --last --all, and the ID of the first session"""
import sys,re; sys.path.insert(0,'.')
from ortak import *
from ayni import F
from devam import ex,knows
from concurrent.futures import ThreadPoolExecutor
def run(v):
    m=Model([X('pwd')]); b,h,w=new(m,files={'a.txt':F}); r={'codex':v,'case':'two worktree sessions, resumed from the main folder'}
    i=[];where=[]
    for x in('FIRST','SECOND'):
        q=ex(v,w,h,'--worktree',x); i.append(re.search(r'session id: (\S+)',q.stderr)[1]); where.append(re.search(r'worktrees/\w+',json.dumps(m.out[-1:]))[0])
    def go(*a):
        q=ex(v,w,h,'resume',*a,'more'); p=re.search(r'worktrees/\w+',json.dumps(m.out[-1:]))
        return {'exit':q.returncode,'knows':knows(m),'ran_in':['first worktree','second worktree'][where.index(p[0])] if p and p[0] in where else 'main folder'}
    r['separate_folders']=where[0]!=where[1]; r['last_all']=go('--last','--all'); r['id_of_first']=go(i[0]); r['last_all_after_that']=go('--last','--all'); clean(b,m); return r
if __name__=='__main__':
    with ThreadPoolExecutor(3) as e,open('kimlik.jsonl','w') as f:
        for r in e.map(run,[v for _ in range(3) for v in BINS]): f.write(json.dumps(r)+'\n'); print(r)

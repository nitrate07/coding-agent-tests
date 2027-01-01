"""Two real Codex sessions at the same time in ONE folder. Session A changes the file first; B read it before that."""
import sys; sys.path.insert(0,'.')
from ortak import *
from concurrent.futures import ThreadPoolExecutor
F='one\ntwo\nthree\nfour\nfive\nsix\nseven\neight\nnine\n'
PA="*** Update File: a.txt\n@@\n one\n-two\n+two by A\n three"
B={'patch, same line':P("*** Update File: a.txt\n@@\n one\n-two\n+two by B\n three"),
   'patch, other line':P("*** Update File: a.txt\n@@\n seven\n-eight\n+eight by B\n nine"),
   'shell writes the whole file':X("printf 'one\\ntwo\\nthree\\nfour\\nfive\\nsix\\nseven\\neight by B\\nnine\\n' > a.txt"),
   'sed on another line':X("sed -i 's/eight/eight by B/' a.txt"),
   'git checkout of the file':X("git checkout -- a.txt; echo exit $?"),
   'git stash':X("git stash; echo exit $?"),
   'git add and commit':X("git add -A && git commit -m B; echo exit $?")}
def one(j):
    v,case,box=(*j,'workspace-write')[:3]; read=threading.Event(); wrote=threading.Event()
    def a2(): read.wait(20); return P(PA)
    def a3(): wrote.set(); return X('sleep 3; cat a.txt')
    ma=Model([X('cat a.txt'),a2,a3]); base,ha,w=new(ma,files={'a.txt':F},sandbox=box)
    def b2(): read.set(); wrote.wait(20); time.sleep(.5); return B[case]
    mb=Model([X('cat a.txt'),b2]); hb=base+'/homeb'; shutil.copytree(ha,hb); t=open(hb+'/config.toml').read().replace(str(ma.srv.server_port),str(mb.srv.server_port)); open(hb+'/config.toml','w').write(t)
    ps=[subprocess.Popen(BINS[v]+['exec','go'],cwd=w,env=env(h),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for h in(ha,hb)]
    er=[p.communicate(timeout=60)[1] for p in ps]; s=open(w+'/a.txt').read()
    r={'codex':v,'case':case,'sandbox':box,'A_kept':'two by A' in s,'B_kept':'by B' in s,'B_tool_answer':json.dumps(mb.out[-1])[-330:],'exit':[p.returncode for p in ps],'commits':git(w,'log','--oneline')[1].count('\n')+1}
    stop(base+'/homeb'); mb.close(); clean(base,ma); return r
if __name__=='__main__':
    with ThreadPoolExecutor(3) as e,open('ayni.jsonl','w') as f:
        for r in e.map(one,[(v,c) for _ in range(3) for v in BINS for c in B]+[(v,c,'danger-full-access') for _ in range(3) for v in BINS for c in('git checkout of the file','git stash','git add and commit')]): f.write(json.dumps(r)+'\n'); f.flush(); print(r if len(sys.argv)>1 else {k:x for k,x in r.items() if k!='B_tool_answer'})

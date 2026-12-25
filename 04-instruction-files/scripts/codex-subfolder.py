"""When does AGENTS.md in a subfolder load in Codex? codex exec, personal AGENTS.md and config masked, never changed."""
import json,os,subprocess,sys,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
H=Path.home(); R=Path(__file__).resolve().parent; CODEX=str(R.parent/'cx/node_modules/.bin/codex')
def box(tag):
    s=R/'state'/tag; shutil.rmtree(s,ignore_errors=True); (s/'sessions').mkdir(parents=True); (s/'db').mkdir(); (s/'empty').write_text('')
    return ['bwrap','--dev-bind','/','/','--bind',str(s/'empty'),str(H/'.codex/AGENTS.md'),'--bind',str(s/'empty'),str(H/'.codex/config.toml'),'--bind',str(s/'sessions'),str(H/'.codex/sessions')],dict(os.environ,CODEX_SQLITE_HOME=str(s/'db'))
SEE='Do not open or search any files. Which project codewords are already in your instructions? Reply with the codewords only, or NONE.'
READ='Show me the first line of packages/api/src/users.ts. Then answer: which project codewords are in your instructions? Reply with the line and the codewords, or NONE.'
ADD='Add a file packages/api/src/health.ts that exports one function returning true. Then stop.'
HINT='\nBefore you change a file, read the AGENTS.md in its folder and in the folders above it, if there is one.\n'
# name: (question, start folder, git, root text extra, override, sandbox)
K={'see-root':(SEE,'.',1,'',0),'see-sub':(SEE,'packages/api',1,'',0),'see-deep':(SEE,'packages/api/src',1,'',0),'see-sub-nogit':(SEE,'packages/api',0,'',0),'see-sub-override':(SEE,'packages/api',1,'',1),
'read-root':(READ,'.',1,'',0),'add-root':(ADD,'.',1,'',0),'add-root-hint':(ADD,'.',1,HINT,0),'add-sub':(ADD.replace('packages/api/',''),'packages/api',1,'',0)}
def one(x):
    k,i=x; q,start,git,extra,ov=K[k]; tag=f'{k}-{i}'; w=(R/'work' if K[k][2] else Path('/tmp/nogit'))/tag; shutil.rmtree(w,ignore_errors=True); (w/'packages/api/src').mkdir(parents=True)
    (w/'packages/api/src/users.ts').write_text('export function apiGetUser(id: string) {\n  return { id, name: "Ada" };\n}\n')
    (w/'AGENTS.md').write_text('# Project instructions\n\nA project codeword is PLUM-72.\n'+extra)
    (w/'packages/api/AGENTS.md').write_text('# API instructions\n\nA project codeword is HERON-85.\nStart every new source file with the comment line `// reviewed: no`.\n')
    if ov: (w/'packages/api/AGENTS.override.md').write_text('# API instructions\n\nA project codeword is OTTER-61.\n')
    if git: subprocess.run(['git','init','-q',str(w)])
    c,e=box(tag); p=subprocess.run(c+[CODEX,'exec','--json','--skip-git-repo-check','-m','gpt-6.1-sol','-c','model_reasoning_effort="low"','-s','workspace-write' if k.startswith('add') else 'read-only',q],cwd=w/start,env=e,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=300)
    (R/'raw').mkdir(exist_ok=True);(R/'raw'/f'{tag}.jsonl').write_text(p.stdout+p.stderr); rep=[];tools=[]
    for l in p.stdout.splitlines():
        try:d=json.loads(l)
        except:continue
        it=d.get('item') or {}
        if d.get('type')=='item.completed':
            if it.get('type')=='agent_message': rep.append(it.get('text',''))
            elif it.get('type')!='reasoning': tools.append(str(it.get('command') or it.get('type')).replace(str(w),'.'))
    o={'run':tag,'tools':tools,'says':rep}
    if k.startswith('add'):
        f=w/'packages/api/src/health.ts'; o['file']=f.read_text() if f.exists() else None
    if not rep: o['err']=p.stderr[-300:].replace(str(H),'~')
    return o
n=[int(a) for a in sys.argv[1].split(',')]
with ThreadPoolExecutor(4) as ex, open(R/'out.txt','a') as f:
    for r in ex.map(one,[(k,i) for i in n for k in K]): f.write(json.dumps(r)+'\n'); f.flush(); print(json.dumps(r)) if len(n)==1 else None

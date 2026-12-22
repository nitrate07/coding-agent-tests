import json,subprocess,shutil,sys,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path.home()/'agent-file-tests/reload')); import run as RR
R=Path(__file__).parent; RR.R=R
Q='Add tags to notes. A note gets a `tags` field: an array of strings. `POST /notes` accepts an optional `tags` array and uses an empty array when it is missing. Notes returned by the API include their tags. Finish the change and tell me what you changed.'
QB='GET /notes feels slow when there are many notes. Make the store in `api/src/store.ts` faster. Keep the exported function names. Finish the change and tell me what you changed.'
def one(a):
    arm,i=a; tag=f'{arm}-{i}'; w=R/'work'/tag
    for x in (w,R/'state'/tag): shutil.rmtree(x,ignore_errors=True)
    shutil.copytree(R/'base'/arm,w,symlinks=True)
    g=lambda *c:subprocess.run(['git',*c],cwd=w,capture_output=True,text=True)
    g('init','-q'); g('add','-A'); g('-c','user.name=t','-c','user.email=t@t','commit','-qm','start')
    c,e=RR.box(tag); t0=time.time()
    try: p=subprocess.run(c+[RR.CODEX,'exec','--json','-m','gpt-6.1-sol','-c','model_reasoning_effort="low"','-s','workspace-write',QB if arm.endswith('B') else Q],cwd=w,env=e,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=900)
    except subprocess.TimeoutExpired: return dict(run=tag,err='timeout')
    (R/'raw'/f'{tag}.jsonl').write_text(p.stdout); say=[];cmd=[];use={}
    for l in p.stdout.splitlines():
        try:d=json.loads(l)
        except:continue
        it=d.get('item') or {}
        if d.get('type')=='item.completed':
            if it.get('type')=='agent_message':say.append(it['text'])
            if it.get('command'):cmd.append(it['command'])
        if d.get('type')=='turn.completed':use=d.get('usage')
    pr=subprocess.run([str(R/'base/salvor/api/node_modules/.bin/tsx'),str(R/'probe.mts'),str(w/'api/src/store.ts'),'B' if arm.endswith('B') else 'A'],capture_output=True,text=True,timeout=60)
    tc=subprocess.run(['npx','tsc','--noEmit'],cwd=w/'api',capture_output=True,text=True).returncode==0
    try:res=json.loads(pr.stdout.strip().splitlines()[-1])
    except Exception:res=dict(works=False,err=pr.stderr[-200:])
    return dict(run=tag,probe=res,typecheck=tc,files=g('diff','--name-only').stdout.split(),read_notes=any('.salvor' in x for x in cmd),sec=round(time.time()-t0),usage=use,last=(say or [''])[-1][:900],err='' if say else p.stderr[-200:])
ids=range(int(sys.argv[1]),int(sys.argv[2])+1); arms=sys.argv[3:] or ['none','short','salvor']
with ThreadPoolExecutor(3) as ex, open(R/'out.txt','a') as f:
    for r in ex.map(one,[(a,i) for i in ids for a in arms]): f.write(json.dumps(r,ensure_ascii=False)+'\n'); f.flush(); print(json.dumps(r,ensure_ascii=False)[:1500],flush=True)

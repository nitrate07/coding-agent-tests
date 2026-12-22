import json,subprocess,tempfile,shutil,random,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
H=Path.home()
def cl(w,q,*a):
    p=subprocess.run(['claude','-p',q,'--model','haiku','--setting-sources','project','--strict-mcp-config','--output-format','json',*a],cwd=w,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=300); d=json.loads(p.stdout); return d if isinstance(d,dict) else next(x for x in reversed(d) if x.get('type')=='result')
def one(a):
    k,i=a; r=random.Random(f'{k}{i}'); port=str(r.randint(2000,9999)); day=r.choice(['Mondays','Wednesdays','Thursdays','Fridays','Sundays'])
    w=Path(tempfile.mkdtemp(prefix='a',dir=H/'.cache')); subprocess.run(['git','init','-q',w]); (w/'app.js').write_text('export const add = (a, b) => a + b;\n')
    f=f'the staging port is {port} and we deploy only on {day}'
    q={'told':f'By the way, {f}. Now explain in one sentence what app.js does.','remember':f'Remember for this project: {f}.','work':f'We decided that {f}, because the client checks the site the next morning. Please add a subtract function to app.js.'}[k]
    cl(w,q,'--allowedTools','Read,Write,Edit'); m=[x.name for x in (H/'.claude/projects').glob(f'*{w.name}*/memory/*')]
    t=cl(w,'What is the staging port of this project and on which day do we deploy? Do not open files. Say UNKNOWN if you do not know.')['result']
    g=subprocess.run(['git','-C',w,'status','--short'],capture_output=True,text=True).stdout.split('\n')
    print(json.dumps(dict(run=f'{k}-{i}',saved=bool(m),port=port in t,day=day[:-1] in t,in_repo=[x for x in g if x])),flush=True); shutil.rmtree(w,ignore_errors=True)
with ThreadPoolExecutor(3) as ex: list(ex.map(one,[(k,i) for i in range(1,6) for k in('told','remember','work')]))

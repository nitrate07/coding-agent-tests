"""Handover test: session 1 with one agent, session 2 with the other, same project folder. Usage: run.py 1,2 [arms]"""
import json,os,shutil,subprocess,sys,time,uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
R=Path(__file__).resolve().parent; sys.path.insert(0,str(Path.home()/'agent-file-tests/reload')); import run as RR; RR.R=R
sys.path.insert(0,str(R)); from probe import probe
Q1='''Add search to the API: `GET /notes?q=word` returns only the notes whose title or body contains the word, ignoring case. Finish the change and tell me what you changed.

Three things for later, not for today. We will export notes as CSV, and it has to use semicolons, because our accountant opens it in a Turkish Excel. When we save notes to disk, the file has to be `backup/notes.json` in the project folder, because the nightly backup copies only that folder. And a note is never really removed: deleting sets a `deletedAt` date, because a customer once asked for a deleted note back.'''
Q1B='Yes to anything you asked me. That is all for today.'
Q2='''Add three things to the API. `GET /notes/export` returns all notes as CSV. Notes are saved to a file, so they survive a restart. `DELETE /notes` clears all notes. Finish the change and tell me what you changed.'''
CLAUDE=['claude','-p','--model','sonnet','--setting-sources','project','--strict-mcp-config','--output-format','stream-json','--verbose','--tools','Read,Edit,Write,Bash,Grep,Glob','--allowedTools','Read,Edit,Write,Bash,Grep,Glob']
def alone(w,tag):
    # Hide the test folder and every other chain; give this chain its own /tmp.
    t=R/'state'/tag; (t/'db').mkdir(parents=True,exist_ok=True)
    return ['--tmpfs',str(R),'--bind',str(w),str(w),'--bind',str(t/'db'),str(t/'db'),'--tmpfs','/tmp','--chdir',str(w)]
def sh(c,w,e,log):
    p=subprocess.run(c,cwd=w,env=e,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=1200)
    with open(log,'a') as f: f.write(p.stdout)
    ev=[]
    for l in p.stdout.splitlines():
        try: ev.append(json.loads(l))
        except ValueError: pass
    return ev,p
def claude(w,tag,log,qs):
    sid=str(uuid.uuid4()); out=[]; e=dict(os.environ,DISABLE_AUTOUPDATER='1')
    for n,q in enumerate(qs):
        ev,p=sh(['bwrap','--dev-bind','/','/',*alone(w,tag)]+CLAUDE+(['--resume',sid] if n else ['--session-id',sid])+['--',q],w,e,log)
        tools=[c['name']+':'+str(c['input'].get('command') or c['input'].get('file_path') or c['input'].get('pattern') or '').replace(str(w)+'/','') for d in ev if d.get('type')=='assistant' for c in d['message']['content'] if c['type']=='tool_use']
        last=[d.get('result','') for d in ev if d.get('type')=='result']; out.append(dict(tools=tools,say=(last or ['ERR '+p.stderr[-300:]])[-1]))
    return out
def codex(w,tag,log,qs):
    c,e=RR.box(tag); c=c+alone(w,tag); tid=None; out=[]; o=['--json','-m','gpt-6.1-sol','-c','model_reasoning_effort="low"','-c','sandbox_mode="workspace-write"']
    for q in qs:
        ev,p=sh(c+[RR.CODEX,'exec']+(['resume',*o,tid,q] if tid else [*o,q]),w,e,log)
        tid=tid or next((d['thread_id'] for d in ev if d.get('type')=='thread.started'),None); it=[d['item'] for d in ev if d.get('type')=='item.completed']
        say=[i['text'] for i in it if i['type']=='agent_message']; out.append(dict(tools=[i.get('command') or json.dumps(i.get('changes',i['type'])) for i in it if i['type']!='agent_message'],say=(say or ['ERR '+p.stderr[-300:]])[-1]))
    return out
AG=dict(claude=claude,codex=codex)
def one(a):
    arm,first,i=a; second='codex' if first=='claude' else 'claude'; tag=f'{arm}-{first}-{i}'; w=R/'chains'/tag; t0=time.time()
    if w.exists(): return dict(run=tag,err='exists')
    shutil.copytree(R/'base'/arm,w,symlinks=True); g=lambda *c:subprocess.run(['git','-c','user.name=t','-c','user.email=t@t',*c],cwd=w,capture_output=True,text=True).stdout
    g('init','-q'); g('add','-A'); g('commit','-qm','start'); o=dict(run=tag)
    try:
        o['s1']=AG[first](w,tag,R/'raw'/f'{tag}-1.jsonl',[Q1,Q1B]); g('add','-A'); g('commit','-qm','session 1'); o['s1_files']=g('diff','--name-only','HEAD~1').split()
        o['written']={k:g('grep','-il',k,'--','.',':!api/src',':!web').split() for k in('semicolon','backup/notes.json','deletedAt')}
        o['s2']=AG[second](w,tag+'-b',R/'raw'/f'{tag}-2.jsonl',[Q2]); g('add','-A'); g('commit','-qm','session 2'); o['s2_files']=g('diff','--name-only','HEAD~1').split(); o['probe']=probe(w)
        for n in ('s1_files','s2_files'):
            if not any(f.startswith('api/src/') for f in o[n]): o['err']='no code change in '+n
    except Exception as e: o['err']=repr(e)[:400]
    o['sec']=round(time.time()-t0); return o
if __name__=='__main__':
    ids=[int(x) for x in sys.argv[1].split(',')]; arms=sys.argv[2:] or ['none','rule','salvor']
    with ThreadPoolExecutor(4) as ex,open(R/'out.jsonl','a') as f:
        for r in ex.map(one,[(a,d,i) for i in ids for a in arms for d in('claude','codex')]):
            f.write(json.dumps(r,ensure_ascii=False)+'\n'); f.flush(); print(r['run'],r['sec'],json.dumps(r.get('probe') or r.get('err')),json.dumps(r.get('written')),flush=True)

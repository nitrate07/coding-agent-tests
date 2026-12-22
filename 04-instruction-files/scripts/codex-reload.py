"""Codex AGENTS.md reload test through a private stdio app-server. Global AGENTS.md, config, sessions and state are masked, never changed."""
import json,os,subprocess,sys,threading,queue,shutil,time
from pathlib import Path
H=Path.home(); R=H/'agent-file-tests/reload'; CODEX=str(H/'.npm-global/bin/codex')
def box(tag):
    s=R/'state'/tag; (s/'sessions').mkdir(parents=True,exist_ok=True); (s/'db').mkdir(exist_ok=True); (s/'empty').write_text('')
    return ['bwrap','--dev-bind','/','/','--bind',str(s/'empty'),str(H/'.codex/AGENTS.md'),'--bind',str(s/'empty'),str(H/'.codex/config.toml'),'--bind',str(s/'sessions'),str(H/'.codex/sessions')],dict(os.environ,CODEX_SQLITE_HOME=str(s/'db'))
class S:
    def __init__(s,tag,log):
        c,e=box(tag); s.p=subprocess.Popen(c+[CODEX,'app-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(str(log)+'.err','a'),text=True,env=e); s.q=queue.Queue(); s.n=0; s.log=open(log,'a')
        threading.Thread(target=s.rd,daemon=True).start(); s.call('initialize',{'clientInfo':{'name':'reload-test','version':'1'},'capabilities':{'experimentalApi':True}}); s.send({'method':'initialized'})
    def rd(s):
        for l in s.p.stdout:
            try: d=json.loads(l)
            except: continue
            if 'delta' not in d.get('method','').lower(): s.log.write(l); s.log.flush()
            s.q.put(d)
    def send(s,d): s.p.stdin.write(json.dumps(d)+'\n'); s.p.stdin.flush()
    def call(s,m,p):
        s.n+=1; i=s.n; s.send({'id':i,'method':m,'params':p}); t=time.time()
        while time.time()-t<120:
            d=s.q.get(timeout=120)
            if d.get('id')==i and 'method' not in d:
                if 'error' in d: raise RuntimeError(m+str(d['error']))
                return d['result']
        raise TimeoutError(m)
    def wait(s,meth):
        items=[]
        while True:
            d=s.q.get(timeout=240); m=d.get('method')
            if m=='item/completed': items.append(d['params']['item'])
            if m==meth: return items
    def ask(s,t,q):
        s.call('turn/start',{'threadId':t,'input':[{'type':'text','text':q}],'effort':'low','model':'gpt-6.1-sol'}); it=s.wait('turn/completed')
        return {'reply':[i['text'] for i in it if i['type']=='agentMessage'],'tools':[i.get('command',i['type']) for i in it if i['type'] not in('agentMessage','userMessage','reasoning')]}
    def compact(s,t): s.call('thread/compact/start',{'threadId':t}); return [i['type'] for i in s.wait('turn/completed')]
    def close(s): s.p.stdin.close(); s.p.wait(timeout=20)
A='# Project instructions\n\nEnd every reply with the word ALDER-1.\n'; B=A.replace('ALDER-1','BIRCH-2')
Q1='What is 2 + 2?'; Q2='Name one primary colour.'; Q3='Without opening any file: which closing word do your project instructions ask for right now? If you see more than one, list them in the order you see them and say which is current.'
def run(sc,i):
    tag=f'{sc}-{i}'; w=R/'work'/tag; shutil.rmtree(w,ignore_errors=True); shutil.rmtree(R/'state'/tag,ignore_errors=True); w.mkdir(parents=True); subprocess.run(['git','init','-q',w]); (w/'AGENTS.md').write_text(A)
    log=R/'raw'/f'{tag}.jsonl'; log.unlink(missing_ok=True); s=S(tag,log); st={'cwd':str(w),'model':'gpt-6.1-sol','approvalPolicy':'never','sandbox':'read-only'}
    t=s.call('thread/start',st)['thread']['id']; o={'run':tag,'before':s.ask(t,Q1)}
    if sc!='keep-compact': (w/'AGENTS.md').write_text(B)
    if 'compact' in sc: o['compact']=s.compact(t)
    if sc=='edit-resume': s.close(); s=S(tag,log); s.call('thread/resume',{'threadId':t,**st})
    if sc=='edit-new': t=s.call('thread/start',st)['thread']['id']
    o['after']=s.ask(t,Q2); o['sees']=s.ask(t,Q3); s.close()
    (R/'raw'/f'{tag}.json').write_text(json.dumps(o,ensure_ascii=False)); print(json.dumps(o,ensure_ascii=False),flush=True)
if __name__=='__main__':
    for a in sys.argv[2:]:
        for i in map(int,sys.argv[1].split(',')):
            try: run(a,i)
            except Exception as e: print('ERR',a,i,repr(e),flush=True)

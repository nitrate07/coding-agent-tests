"""Real Codex app-server + fake local model: what comes back after Codex changed a file? No model quota used."""
import json,os,subprocess,sys,threading,time,tempfile,shutil,queue
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
HOOK=False # hooks are tested with codex exec, see exec_tui.py
ROOT=os.path.dirname(os.path.abspath(__file__))
BINS={'0.173.0':os.path.expanduser('~/.npm-global/lib/node_modules/@openai/codex/bin/codex.js'),'0.180.0':os.environ.get('CODEX180','')}
START={'a.txt':'one\ntwo OLDTEXT\nthree\n','gone.txt':'tracked OLDTEXT\n','.gitignore':'.env\n'}
def files(ws):
    return {n:open(ws+'/'+n).read() for n in sorted(os.listdir(ws)) if os.path.isfile(ws+'/'+n)}
def git(ws,*a):
    r=subprocess.run(['git','-C',ws,*a],capture_output=True,text=True); return r.returncode,(r.stdout+r.stderr).strip()
def P(body): return {'type':'custom_tool_call','call_id':'c1','name':'apply_patch','input':'*** Begin Patch\n'+body+'\n*** End Patch'}
def X(cmd): return {'type':'function_call','call_id':'c1','name':'exec_command','arguments':json.dumps({'cmd':cmd,'yield_time_ms':5000})}
EDIT='*** Update File: a.txt\n@@\n one\n-two OLDTEXT\n+two CHANGED\n three'
CASES={'edit, patch':P(EDIT),'edit, shell':X("sed -i 's/OLDTEXT/CHANGED/' a.txt"),
 'new file, patch':P('*** Add File: new.txt\n+hi'),'new file, shell':X('echo hi > new.txt'),
 'delete tracked, patch':P('*** Delete File: gone.txt'),'delete tracked, shell':X('rm gone.txt'),
 'delete untracked, patch':P('*** Delete File: note.txt'),'delete untracked, shell':X('rm note.txt'),
 'change ignored .env, shell':X('echo KEY=new > .env'),'delete ignored .env, shell':X('rm .env')}
def run(ver,name,item,hook=False,undo_flag=False,own_edit=False,limit=40):
    base=tempfile.mkdtemp(prefix='t-',dir=ROOT); home=base+'/home'; ws=base+'/ws'; os.makedirs(home); os.makedirs(ws)
    git(ws,'init','-q'); git(ws,'config','user.name','t'); git(ws,'config','user.email','t@example.com')
    for n,t in START.items(): open(ws+'/'+n,'w').write(t)
    git(ws,'add','-A'); git(ws,'commit','-qm','start')
    open(ws+'/note.txt','w').write('untracked OLDTEXT\n'); open(ws+'/.env','w').write('KEY=OLDTEXT\n')
    if own_edit: open(ws+'/a.txt','w').write(START['a.txt'].replace('three','three MINE'))
    if own_edit: item=P(EDIT.replace('\n three',''))
    before=files(ws); st={'n':0,'out':[]}
    class H(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b'{}')
        def do_POST(self):
            body=json.loads(self.rfile.read(int(self.headers.get('content-length',0))) or b'{}')
            st['out']+=[i.get('output') for i in body.get('input',[]) if i.get('type','').endswith('call_output')]
            st['n']+=1
            it=item if st['n']==1 else {'type':'message','role':'assistant','content':[{'type':'output_text','text':'done'}]}
            self.send_response(200); self.send_header('content-type','text/event-stream'); self.end_headers()
            for e in ({'type':'response.created','response':{'id':'r'}},{'type':'response.output_item.done','output_index':0,'item':it},{'type':'response.completed','response':{'id':'r','usage':{'input_tokens':1,'output_tokens':1,'total_tokens':2}}}):
                self.wfile.write(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n".encode())
    srv=ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
    cfg='model="gpt-5.5"\nmodel_provider="fake"\napproval_policy="never"\nsandbox_mode="workspace-write"\n'
    if undo_flag: cfg+='[features]\nundo=true\n'
    cfg+=f'[model_providers.fake]\nname="fake"\nbase_url="http://127.0.0.1:{srv.server_port}/v1"\nwire_api="responses"\n[projects."{ws}"]\ntrust_level="trusted"\n'
    if hook: cfg+=f'[[hooks.UserPromptSubmit]]\n[[hooks.UserPromptSubmit.hooks]]\ntype="command"\ncommand="sh {ROOT}/snapshot.sh"\ntimeout=30\n'
    open(home+'/config.toml','w').write(cfg)
    p=subprocess.Popen(['node',BINS[ver]]+(['--dangerously-bypass-hook-trust'] if hook else [])+['app-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(base+'/err.txt','w'),text=True,env={**os.environ,'CODEX_HOME':home},cwd=ws)
    q=queue.Queue(); threading.Thread(target=lambda:[q.put(l) for l in p.stdout],daemon=True).start()
    def send(o): p.stdin.write(json.dumps(o)+'\n'); p.stdin.flush()
    def wait(f):
        end=time.time()+limit
        while time.time()<end:
            try: m=json.loads(q.get(timeout=1))
            except queue.Empty:
                if p.poll() is not None: raise RuntimeError(open(base+'/err.txt').read()[-400:])
                continue
            if f(m): return m
        raise RuntimeError('timeout')
    r={'codex':ver,'test':name,'hook':hook,'undo_flag':undo_flag}
    try:
        send({'id':1,'method':'initialize','params':{'clientInfo':{'name':'test','version':'1'},'capabilities':{'experimentalApi':True}}}); wait(lambda m:m.get('id')==1); send({'method':'initialized'})
        send({'id':2,'method':'thread/start','params':{'cwd':ws,'historyMode':'paginated'}}); m=wait(lambda m:m.get('id')==2)
        if 'error' in m: raise RuntimeError(str(m['error']))
        tid=m['result']['thread']['id']
        send({'id':3,'method':'turn/start','params':{'threadId':tid,'input':[{'type':'text','text':'go'}]}})
        t=wait(lambda m:m.get('method')=='turn/completed'); r['turn']=t['params']['turn']['status']
        after=files(ws); r['changed']=after!=before
        send({'id':4,'method':'thread/revert','params':{'threadId':tid,'beforeTurnId':t['params']['turn']['id']}}); m=wait(lambda m:m.get('id')==4)
        r['revert']='ok' if 'result' in m else m['error']['message'][:200]
        r['turns_left']=len(m.get('result',{}).get('thread',{}).get('turns',[])) if 'result' in m else None
        r['files_back_after_revert']=files(ws)==before
        r['tool_output']=str(st['out'][-1])[-160:] if st['out'] else None
        log=''.join(open(os.path.join(d,f),errors='ignore').read() for d,_,fs in os.walk(home+'/sessions') for f in fs if f.endswith('.jsonl'))
        r['old_text_in_session_file']='OLDTEXT' in log.replace("s/OLDTEXT/",'')
        if hook:
            refs=git(ws,'for-each-ref','--format=%(refname)','refs/codex')[1].split(); r['snapshots']=len(refs); r['index_untouched']=git(ws,'diff','--cached','--name-only')[1]==''
            if refs:
                git(ws,'worktree','add','--detach',base+'/before',refs[-1]); got=files(base+'/before'); got.pop('.git',None)
                r['snapshot_has']={n:got.get(n)==t for n,t in before.items()}
        else:
            r['stash']=git(ws,'stash','push','-u')[1][:120]; now=files(ws)
            r['after_stash']={n:now.get(n)==t for n,t in before.items()}; r['new_file_gone']='new.txt' not in now
            r['pop']=git(ws,'stash','pop')[0]; r['same_after_pop']=files(ws)==after
    except Exception as e: r['error']=repr(e)[:500]
    finally:
        p.terminate(); p.wait(); srv.shutdown(); shutil.rmtree(base,ignore_errors=True)
    return r
if __name__=='__main__':
    out,reps=sys.argv[1],int(sys.argv[2]); only=sys.argv[3:] 
    J=[(v,n,i,k) for _ in range(reps) for v in BINS for n,i,k in
       [(n,i,{}) for n,i in CASES.items()]+([(n,i,{'hook':True}) for n,i in CASES.items()] if HOOK else [])+
       [('edit, patch',CASES['edit, patch'],{'undo_flag':True}),('own edit in the same file',None,{'own_edit':True})] if not only or n in only]
    with ThreadPoolExecutor(5) as ex, open(out,'w') as f:
        for r in ex.map(lambda j:run(j[0],j[1],j[2],**j[3]),J): f.write(json.dumps(r)+'\n'); f.flush()

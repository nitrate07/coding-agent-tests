"""Hook snapshots with `codex exec`, and /undo and Esc Esc in the real terminal interface (tmux). Fake local model."""
import json,os,subprocess,sys,threading,time,tempfile,shutil
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from cleanup import stop
from harness import BINS,CASES,START,EDIT,P,files,git,ROOT
def setup(item,hook,own=False):
    base=tempfile.mkdtemp(prefix='e-',dir=ROOT); home=base+'/home'; ws=base+'/ws'; os.makedirs(home); os.makedirs(ws)
    git(ws,'init','-q'); git(ws,'config','user.name','t'); git(ws,'config','user.email','t@example.com')
    for n,t in START.items(): open(ws+'/'+n,'w').write(t)
    git(ws,'add','-A'); git(ws,'commit','-qm','start')
    open(ws+'/note.txt','w').write('untracked OLDTEXT\n'); open(ws+'/.env','w').write('KEY=OLDTEXT\n')
    if own: open(ws+'/a.txt','w').write(START['a.txt'].replace('three','three MINE')); item=P(EDIT.replace('\n three',''))
    st={'n':0,'log':[]}
    class H(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b'{}')
        def do_POST(self):
            raw=self.rfile.read(int(self.headers.get('content-length',0))); st['log'].append(raw.decode(errors='ignore'))
            body=json.loads(raw or b'{}'); last=(body.get('input') or [{}])[-1]
            first=bool(body.get('tools')) and st['n']<3 and '"go' in json.dumps(body.get('input')) .replace('change a.txt','"go') and not any(i.get('type','').endswith('call_output') for i in body.get('input',[])); st['n']+=first
            it=item if first else {'type':'message','role':'assistant','content':[{'type':'output_text','text':'done'}]}
            self.send_response(200); self.send_header('content-type','text/event-stream'); self.end_headers()
            for e in ({'type':'response.created','response':{'id':'r'}},{'type':'response.output_item.done','output_index':0,'item':it},{'type':'response.completed','response':{'id':'r','usage':{'input_tokens':1,'output_tokens':1,'total_tokens':2}}}):
                self.wfile.write(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n".encode())
    srv=ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
    cfg='model="gpt-5.5"\nmodel_provider="fake"\napproval_policy="never"\nsandbox_mode="workspace-write"\ncheck_for_update_on_startup=false\n'
    cfg+=f'[model_providers.fake]\nname="fake"\nbase_url="http://127.0.0.1:{srv.server_port}/v1"\nwire_api="responses"\n[projects."{ws}"]\ntrust_level="trusted"\n'
    if hook: cfg+=f'[[hooks.UserPromptSubmit]]\n[[hooks.UserPromptSubmit.hooks]]\ntype="command"\ncommand="sh {ROOT}/snapshot.sh"\ntimeout=30\n'
    cfg+='[notice.model_migrations]\n"gpt-5.5"="gpt-6-sol"\n'
    open(home+'/config.toml','w').write(cfg); return base,home,ws,srv,st
def hook(ver,name,item,own=False):
    base,home,ws,srv,st=setup(item,True,own); before=files(ws); r={'codex':ver,'test':name,'hook':True}
    try:
        p=subprocess.run(['node',BINS[ver],'exec','--dangerously-bypass-hook-trust','go'],cwd=ws,env={**os.environ,'CODEX_HOME':home},stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=45)
        r['exit']=p.returncode; r['changed']=files(ws)!=before; r['stderr']=p.stderr[-250:]
        refs=git(ws,'for-each-ref','--format=%(refname)','refs/codex')[1].split(); r['snapshots']=len(refs)
        r['index_untouched']=git(ws,'diff','--cached','--name-only')[1]==''; r['branch_log']=git(ws,'log','--oneline')[1].count('\n')+1
        if refs:
            r['worktree']=git(ws,'worktree','add','--detach',base+'/before',refs[-1])[0]; got=files(base+'/before'); got.pop('.git',None)
            r['snapshot_has']={n:got.get(n)==t for n,t in before.items()}
    except Exception as e: r['error']=repr(e)[:400]
    finally: srv.shutdown(); shutil.rmtree(base,ignore_errors=True)
    return r
def tui(ver,rep,kind):
    base,home,ws,srv,st=setup(CASES['edit, patch'],False); before=files(ws); s=f'cx{ver[2:5]}{rep}{kind}{os.getpid()}'
    T=lambda *a:subprocess.run(['tmux','-L',s,*a],capture_output=True,text=True).stdout
    def shot(n): t=T('capture-pane','-p','-t',s); r[n]=t.strip()[-1500:]; return t
    r={'codex':ver,'test':'terminal, '+kind}
    try:
        def until(f,sec=20):
            end=time.time()+sec
            while time.time()<end:
                if f(): return True
                time.sleep(.3)
            return False
        cap=lambda:T('capture-pane','-p','-t',s)
        T('new-session','-d','-s',s,'-x','110','-y','40','-c',ws,f'CODEX_HOME={home} node {BINS[ver]}')
        until(lambda:'for shortcuts' in cap()); time.sleep(3)
        if 'Use existing model' in cap(): T('send-keys','-t',s,'Down'); time.sleep(.4); T('send-keys','-t',s,'Enter'); time.sleep(1.5)
        shot('start')
        T('send-keys','-t',s,'-l','change a.txt'); until(lambda:'change a.txt' in cap(),8); time.sleep(1); T('send-keys','-t',s,'Enter')
        for _ in range(6):
            if until(lambda:files(ws)!=before,4): break
            T('send-keys','-t',s,'Enter')
        until(lambda:files(ws)!=before and 'done' in cap()); time.sleep(1); shot('turn'); after=files(ws); r['changed']=after!=before
        if kind=='undo':
            T('send-keys','-t',s,'-l','/undo'); time.sleep(1); T('send-keys','-t',s,'Enter'); r['message']=until(lambda:"Unrecognized command '/undo'" in cap(),5); shot('undo_sent'); r['files_back']=files(ws)==before; r['same_as_after_turn']=files(ws)==after
            return r
        T('send-keys','-t',s,'Escape'); until(lambda:'esc again' in cap(),4); shot('esc1'); T('send-keys','-t',s,'Escape'); time.sleep(1); shot('esc2')
        T('send-keys','-t',s,'Enter'); r['message']=until(lambda:'File changes are unchanged' in cap(),6); shot('esc_enter'); r['files_back']=files(ws)==before; r['same_as_after_turn']=files(ws)==after
    except Exception as e: r['error']=repr(e)[:400]
    finally: T('kill-server'); stop(base); time.sleep(1); srv.shutdown(); shutil.rmtree(base,ignore_errors=True)
    return r
if __name__=='__main__':
    mode,out,reps=sys.argv[1],sys.argv[2],int(sys.argv[3])
    J=[(tui,(v,k,d)) for k in range(reps) for v in BINS for d in('undo','esc')] if mode=='tui' else [(hook,(v,n,i,o)) for _ in range(reps) for v in BINS for n,i,o in [(n,i,False) for n,i in CASES.items()]+[('own edit in the same file',None,True)]]
    with ThreadPoolExecutor(int(os.environ.get('WORKERS','3'))) as ex, open(out,'w') as f:
        for r in ex.map(lambda j:j[0](*j[1]),J): f.write(json.dumps(r)+'\n'); f.flush()

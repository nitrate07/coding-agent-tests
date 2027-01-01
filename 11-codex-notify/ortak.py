"""Shared parts: real Codex + a small local program that plays the model. No model quota used."""
import json,os,pty,select,shutil,signal,subprocess,tempfile,threading,time,fcntl,struct,termios
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
ROOT=os.path.dirname(os.path.abspath(__file__))
BINS={'0.173.0':['node',os.path.expanduser('~/.npm-global/lib/node_modules/@openai/codex/bin/codex.js')],
      '0.180.0':[os.path.expanduser('~/.codex/packages/app-server-daemon/releases/0.180.0-x86_64-unknown-linux-musl/bin/codex')]}
def X(cmd,**k): return {'type':'function_call','call_id':'c'+os.urandom(3).hex(),'name':'exec_command','arguments':json.dumps({'cmd':cmd,'yield_time_ms':30000,**k})}
def P(body): return {'type':'custom_tool_call','call_id':'c'+os.urandom(3).hex(),'name':'apply_patch','input':'*** Begin Patch\n'+body+'\n*** End Patch'}
def say(t): return {'type':'message','role':'assistant','content':[{'type':'output_text','text':t}]}
class Model:
    """steps: list of items or callables; one per model request in a turn. 'FAIL' answers HTTP 400."""
    def __init__(s,steps,final='done'):
        s.steps=steps; s.out=[]; s.n=0
        class H(BaseHTTPRequestHandler):
            def log_message(self,*a): pass
            def do_GET(self): self.send_response(200); self.end_headers(); self.wfile.write(b'{}')
            def do_POST(self):
                b=json.loads(self.rfile.read(int(self.headers.get('content-length',0))) or b'{}'); inp=b.get('input',[])
                last=max([i for i,x in enumerate(inp) if x.get('role')=='user'] or [0])
                outs=[x.get('output') for x in inp[last:] if x.get('type','').endswith('call_output')]
                s.out=[x.get('output') for x in inp if x.get('type','').endswith('call_output')]; s.last_input=inp
                k=len(outs); it=s.steps[k] if b.get('tools') and k<len(s.steps) else say(final)
                if callable(it): it=it()
                s.n+=1
                if it=='FAIL': self.send_response(400); self.end_headers(); self.wfile.write(b'{"error":{"message":"test failure"}}'); return
                self.send_response(200); self.send_header('content-type','text/event-stream'); self.end_headers()
                for e in ({'type':'response.created','response':{'id':'r'}},{'type':'response.output_item.done','output_index':0,'item':it},{'type':'response.completed','response':{'id':'r','usage':{'input_tokens':1,'output_tokens':1,'total_tokens':2}}}):
                    try: self.wfile.write(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n".encode())
                    except OSError: return
        s.srv=ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=s.srv.serve_forever,daemon=True).start()
    def close(s): s.srv.shutdown()
def git(ws,*a):
    r=subprocess.run(['git','-C',ws,*a],capture_output=True,text=True); return r.returncode,(r.stdout+r.stderr).strip()
def new(model,top='',tables='',files=None,approval='never',sandbox='workspace-write'):
    base=tempfile.mkdtemp(prefix='e-',dir=os.environ.get('TESTDIR',ROOT)); home=base+'/home'; ws=base+'/ws'; os.makedirs(home); os.makedirs(ws)
    git(ws,'init','-q','-b','main'); git(ws,'config','user.name','t'); git(ws,'config','user.email','t@example.com')
    for n,t in (files or {'a.txt':'one\ntwo\nthree\n'}).items(): open(ws+'/'+n,'w').write(t)
    git(ws,'add','-A'); git(ws,'commit','-qm','start')
    R=lambda x:x.replace('BASE',base)
    open(home+'/config.toml','w').write(f'model="gpt-5.5"\nmodel_provider="fake"\napproval_policy="{approval}"\nsandbox_mode="{sandbox}"\ncheck_for_update_on_startup=false\n{R(top)}\n'
      f'[model_providers.fake]\nname="fake"\nbase_url="http://127.0.0.1:{model.srv.server_port}/v1"\nwire_api="responses"\nrequest_max_retries=0\nstream_max_retries=0\n'
      f'[projects."{ws}"]\ntrust_level="trusted"\n[notice.model_migrations]\n"gpt-5.5"="gpt-6-sol"\n{R(tables)}\n')
    return base,home,ws
def env(home,**k): return {**{a:b for a,b in os.environ.items() if not a.startswith(('CODEX','TMUX','CLAUDE'))},'CODEX_HOME':home,**k}
def stop(prefix):
    for p in filter(str.isdigit,os.listdir('/proc')):
        if int(p)==os.getpid(): continue
        try: e=open(f'/proc/{p}/environ','rb').read().decode(errors='ignore')
        except OSError: continue
        if f'\0CODEX_HOME={prefix}' in '\0'+e:
            try: os.kill(int(p),signal.SIGTERM)
            except OSError: pass
def clean(base,model):
    stop(base); time.sleep(.3); model.close(); shutil.rmtree(base,ignore_errors=True)
class Term:
    """A real terminal (pty): keeps every raw byte, so bells and OSC 9 messages can be counted."""
    def __init__(s,cmd,cwd,e):
        s.buf=b''; s.pid,s.fd=pty.fork()
        if s.pid==0: os.chdir(cwd); os.execvpe(cmd[0],cmd,{**e,'TERM':e.get('TERM','xterm-256color')})
        fcntl.ioctl(s.fd,termios.TIOCSWINSZ,struct.pack('HHHH',40,110,0,0)); s.on=True; threading.Thread(target=s.read,daemon=True).start()
    def read(s):
        while s.on:
            try:
                if select.select([s.fd],[],[],.2)[0]:
                    d=os.read(s.fd,65536); s.buf+=d
                    if b'\x1b[6n' in d: os.write(s.fd,b'\x1b[1;1R')
                    if b'\x1b[c' in d: os.write(s.fd,b'\x1b[?62;c')
            except OSError: break
    def key(s,t): os.write(s.fd,t.encode() if isinstance(t,str) else t)
    def until(s,f,sec=20):
        end=time.time()+sec
        while time.time()<end:
            if f(): return True
            time.sleep(.15)
        return False
    def close(s):
        s.on=False
        try: os.close(s.fd)
        except OSError: pass
        try: os.kill(s.pid,signal.SIGTERM)
        except OSError: pass
        try: os.waitpid(s.pid,0)
        except OSError: pass

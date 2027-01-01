"""Extra checks: the phone script, slow commands, untrusted hooks, project-level notify."""
import sys; sys.path.insert(0,'.')
from ortak import *
from olc import rows,LOGN,LOGH
from concurrent.futures import ThreadPoolExecutor
def ex(v,b,h,w,flag=True,**k):
    t=time.time(); p=subprocess.run(BINS[v]+(['--dangerously-bypass-hook-trust'] if flag else [])+['exec','go'],cwd=w,env=env(h,**k),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=80); return p,round(time.time()-t,1)
H=lambda c,t=30,extra='':f'[[hooks.Stop]]\n[[hooks.Stop.hooks]]\ntype="command"\ncommand="{c}"\ntimeout={t}\n{extra}'
def one(v,case):
    m=Model([X('echo hi')]); r={'codex':v,'case':case}; tg=[]
    try:
        if case=='none': b,h,w=new(m); _,r['sec']=ex(v,b,h,w)
        if case=='notify sleeps 8 s': b,h,w=new(m,top='notify=["sh","-c","sleep 8; touch BASE/slow"]'); _,r['sec']=ex(v,b,h,w); r['done_at_exit']=os.path.exists(b+'/slow'); time.sleep(9); r['done_later']=os.path.exists(b+'/slow')
        if case=='Stop hook sleeps 8 s': b,h,w=new(m,tables=H('sleep 8; touch BASE/slow')); _,r['sec']=ex(v,b,h,w); r['done_at_exit']=os.path.exists(b+'/slow')
        if case=='Stop hook sleeps 8 s, timeout 3': b,h,w=new(m,tables=H('sleep 8; touch BASE/slow',3)); p,r['sec']=ex(v,b,h,w); r['exit']=p.returncode; r['err']=[l for l in p.stderr.splitlines() if 'ook' in l][:4]; time.sleep(6); r['done_later']=os.path.exists(b+'/slow')
        if case=='hook not trusted': b,h,w=new(m,tables=H('sh BASE/h.sh')); open(b+'/h.sh','w').write(LOGH.replace('BASE',b)); p,r['sec']=ex(v,b,h,w,False); r['hook_ran']=bool(rows(b+'/hook.log')); r['err']=[l for l in p.stderr.splitlines() if 'ook' in l][:4]
        if case=='notify in the project config': 
            b,h,w=new(m); open(b+'/n.sh','w').write(LOGN.replace('BASE',b)); os.makedirs(w+'/.codex'); open(w+'/.codex/config.toml','w').write(f'notify=["sh","{b}/n.sh"]\n'); p,_=ex(v,b,h,w); time.sleep(1); r['notify_ran']=bool(rows(b+'/notify.log')); r['err']=[l for l in p.stderr.splitlines() if 'notify' in l or 'ignor' in l][:4]
        if case=='phone script':
            class T(BaseHTTPRequestHandler):
                def log_message(self,*a): pass
                def do_POST(self): tg.append((self.path,self.rfile.read(int(self.headers['content-length'])).decode())); self.send_response(200); self.end_headers(); self.wfile.write(b'{}')
            s=ThreadingHTTPServer(('127.0.0.1',0),T); threading.Thread(target=s.serve_forever,daemon=True).start()
            b,h,w=new(m,tables=H('python3 BASE/.codex/alert.py',15)); os.makedirs(b+'/.codex'); open(b+'/.codex/telegram','w').write('123:TEST 42\n')
            open(b+'/.codex/alert.py','w').write(open('alert.py').read().replace('https://api.telegram.org',f'http://127.0.0.1:{s.server_port}'))
            p,_=ex(v,b,h,w,HOME=b); r['exit']=p.returncode; r['sent']=list(tg)
            s.shutdown(); s.server_close(); p,_=ex(v,b,h,w,HOME=b); r['exit_when_telegram_is_down']=p.returncode; r['err']=[l for l in p.stderr.splitlines() if 'ook' in l][:4]
    except Exception as e: r['error']=repr(e)[:300]
    clean(b,m); return r
if __name__=='__main__':
    C=['none','notify sleeps 8 s','Stop hook sleeps 8 s','Stop hook sleeps 8 s, timeout 3','hook not trusted','notify in the project config','phone script']
    J=[(v,c) for _ in range(int(sys.argv[2])) for v in BINS for c in C]
    with ThreadPoolExecutor(4) as e,open(sys.argv[1],'w') as f:
        for r in e.map(lambda j:one(*j),J): f.write(json.dumps(r)+'\n'); f.flush(); print(r)

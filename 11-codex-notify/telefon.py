"""Final phone script with codex exec: success, model failure (|| line), Telegram down."""
from ek import *
def one(j):
    v,case=j; tg=[]
    class T(BaseHTTPRequestHandler):
        def log_message(s,*a): pass
        def do_POST(s): tg.append(s.rfile.read(int(s.headers['content-length'])).decode()); s.send_response(401 if case=='wrong token' else 200); s.end_headers(); s.wfile.write(b'{}')
    s=ThreadingHTTPServer(('127.0.0.1',0),T); threading.Thread(target=s.serve_forever,daemon=True).start()
    m=Model(['FAIL'] if case=='failure' else [X('echo hi')]); b,h,w=new(m,tables=H('python3 BASE/.codex/alert.py',15)); os.makedirs(b+'/.codex'); open(b+'/.codex/telegram','w').write('123:TEST 42\n')
    open(b+'/.codex/alert.py','w').write(open('alert.py').read().replace('https://api.telegram.org',f'http://127.0.0.1:{s.server_port}'))
    if case=='telegram down': s.shutdown(); s.server_close()
    cmd=' '.join(BINS[v])+' --dangerously-bypass-hook-trust exec "go"'+(' || python3 ~/.codex/alert.py "Codex failed: my-project"' if case=='failure' else '')
    p=subprocess.run(['bash','-c',cmd],cwd=w,env=env(h,HOME=b),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=60)
    r={'codex':v,'case':case,'exit':p.returncode,'sent':tg,'hook':[l for l in p.stderr.splitlines() if l.startswith('hook:')],'direct':''}
    d=subprocess.run(['python3',b+'/.codex/alert.py','test'],env=env(h,HOME=b),capture_output=True,text=True); r['direct']=d.stderr.strip()[:120]; r['direct_exit']=d.returncode; r['sent']=list(tg)
    if case!='telegram down': s.shutdown()
    clean(b,m); return r
with ThreadPoolExecutor(4) as e,open('telefon.jsonl','w') as f:
    for r in e.map(one,[(v,c) for _ in range(3) for v in BINS for c in('success','failure','telegram down','wrong token')]): f.write(json.dumps(r)+'\n'); print(r)

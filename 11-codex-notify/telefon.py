"""Final phone script with the three hooks from the article: success, model failure (codex exec and terminal), failures with Codex's default retries, Telegram down, wrong token."""
from ek import *
HK=''.join(f'[[hooks.{e}]]\n[[hooks.{e}.hooks]]\ntype="command"\ncommand="python3 BASE/.codex/alert.py"\ntimeout=15\n' for e in('Stop','PermissionRequest','PostModelRequest'))
def one(j):
    v,case=j; tg=[]
    class T(BaseHTTPRequestHandler):
        def log_message(s,*a): pass
        def do_POST(s): tg.append(s.rfile.read(int(s.headers['content-length'])).decode()); s.send_response(401 if case=='wrong token' else 200); s.end_headers(); s.wfile.write(b'{}')
    s=ThreadingHTTPServer(('127.0.0.1',0),T); threading.Thread(target=s.serve_forever,daemon=True).start()
    m=Model(['FAIL'] if 'failure' in case else [X('echo hi')]); b,h,w=new(m,tables=HK); os.makedirs(b+'/.codex'); open(b+'/.codex/telegram','w').write('123:TEST 42\n')
    open(b+'/.codex/alert.py','w').write(open('alert.py').read().replace('https://api.telegram.org',f'http://127.0.0.1:{s.server_port}'))
    if case=='telegram down': s.shutdown(); s.server_close()
    if 'default retries' in case:
        import re; c=re.sub(r'(request|stream)_max_retries=0\n','',open(h+'/config.toml').read()); assert '_max_retries' not in c; open(h+'/config.toml','w').write(c)
        H=m.srv.RequestHandlerClass; good=H.do_POST; seen=[]
        def post(q):
            seen.append(1)
            if 'recovers' in case and len(seen)>1: return good(q)
            q.rfile.read(int(q.headers.get('content-length',0))); m.n+=1; q.send_response(200); q.send_header('content-type','text/event-stream'); q.end_headers(); q.wfile.write(b'event: response.created\ndata: {"type":"response.created","response":{"id":"r"}}\n\n')
        H.do_POST=post
    if case=='failure in the terminal':
        x=Term(BINS[v]+['--dangerously-bypass-hook-trust'],w,env(h,HOME=b)); r={'codex':v,'case':case,'ready':x.until(lambda:b'shortcuts' in x.buf,20)}; time.sleep(3); k=len(x.buf); x.key('go now'); time.sleep(1); x.key('\r'); r['reached']=x.until(lambda:b'failure' in x.buf[k:],15); time.sleep(3); x.close(); r['sent']=list(tg)
    else:
        p=subprocess.run(BINS[v]+['--dangerously-bypass-hook-trust','exec','go'],cwd=w,env=env(h,HOME=b),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=60)
        r={'codex':v,'case':case,'exit':p.returncode,'sent':list(tg),'hook':[l for l in p.stderr.splitlines() if l.startswith('hook:')]}
    d=subprocess.run(['python3',b+'/.codex/alert.py','test'],env=env(h,HOME=b),capture_output=True,text=True); r['direct']=d.stderr.strip()[:120]; r['direct_exit']=d.returncode
    if case!='telegram down': s.shutdown()
    clean(b,m); return r
with ThreadPoolExecutor(4) as e,open('telefon.jsonl','w') as f:
    for r in e.map(one,[(v,c) for _ in range(3) for v in BINS for c in('success','failure','failure in the terminal','telegram down','wrong token','answer breaks off, default retries','answer breaks off once, then recovers, default retries')]): f.write(json.dumps(r)+'\n'); print(r)

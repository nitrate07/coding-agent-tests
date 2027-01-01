"""Does the PostModelRequest hook report a failed model request? HTTP 400 (not retried), HTTP 500 with retries, usage limit (429), closed connection, Esc during a request, and a normal run."""
import sys; sys.path.insert(0,'.')
from olc import *
HK=''.join(f'[[hooks.{e}]]\n[[hooks.{e}.hooks]]\ntype="command"\ncommand="sh BASE/h.sh"\ntimeout=30\n' for e in('Stop','PostModelRequest'))
def one(v,mode,case):
    m=Model([X('echo hi')] if case=='ok' else ['FAIL']*9); b,h,w=new(m,tables=HK); open(b+'/h.sh','w').write(LOGH.replace('BASE',b)); r={'codex':v,'mode':mode,'case':case}
    if case=='500 with 2 retries':
        H=m.srv.RequestHandlerClass
        def post(s): s.rfile.read(int(s.headers.get('content-length',0))); m.n+=1; s.send_response(500); s.end_headers(); s.wfile.write(b'{"error":{"message":"test failure"}}')
        H.do_POST=post; c=open(h+'/config.toml').read().replace('request_max_retries=0','request_max_retries=2'); open(h+'/config.toml','w').write(c)
    if case in('usage limit (429)','connection closed','Esc during the request'):
        H=m.srv.RequestHandlerClass
        def post(s):
            s.rfile.read(int(s.headers.get('content-length',0))); m.n+=1
            if case=='connection closed': s.connection.shutdown(2); s.close_connection=True; return
            if case=='Esc during the request': time.sleep(12); return
            s.send_response(429); s.send_header('content-type','application/json'); s.end_headers(); s.wfile.write(b'{"error":{"type":"usage_limit_reached","message":"limit","plan_type":"plus","resets_in_seconds":3600}}')
        H.do_POST=post
    if mode=='exec': p=subprocess.run(BINS[v]+['--dangerously-bypass-hook-trust','exec','go'],cwd=w,env=env(h),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=60); time.sleep(1.5); r['exit']=p.returncode
    else:
        t=Term(BINS[v]+['--dangerously-bypass-hook-trust'],w,env(h)); r['ready']=t.until(lambda:b'shortcuts' in t.buf,20); time.sleep(3); k=len(t.buf); t.key('go now'); time.sleep(1); t.key('\r'); r['reached']=(time.sleep(3),t.key('\x1b'),t.until(lambda:b'nterrupted' in t.buf[k:],10))[2] if case=='Esc during the request' else t.until(lambda:(b'done' if case=='ok' else b'failure') in t.buf[k:],15); time.sleep(2.5); t.close()
    R=rows(b+'/hook.log'); r['requests']=m.n; r['hooks']=[(x['hook_event_name'],x.get('status'),str(x.get('error'))[:120]) for x in R]; r['keys']=sorted({a for x in R if x['hook_event_name']=='PostModelRequest' for a in x}); clean(b,m); return r
if __name__=='__main__':
    J=[(v,a,c) for _ in range(3) for v in BINS for a,c in(('exec','ok'),('exec','fail'),('tui','ok'),('tui','fail'),('exec','500 with 2 retries'),('exec','usage limit (429)'),('exec','connection closed'),('tui','Esc during the request'))]
    with ThreadPoolExecutor(5) as ex,open('hata.jsonl','w') as f:
        for r in ex.map(lambda j:one(*j),J): f.write(json.dumps(r)+'\n')

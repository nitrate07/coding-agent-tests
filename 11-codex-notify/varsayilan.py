"""Failures with Codex's default retry settings (no *_max_retries lines), and the text of the hook review screens."""
import sys,re; sys.path.insert(0,'.')
from hata import *
def retry(j):
    v,case=j; m=Model([]); b,h,w=new(m,tables=HK); open(b+'/h.sh','w').write(LOGH.replace('BASE',b))
    def post(s):
        s.rfile.read(int(s.headers.get('content-length',0))); m.n+=1
        if case=='connection closed': s.connection.shutdown(2); s.close_connection=True; return
        if case=='answer breaks off': s.send_response(200); s.send_header('content-type','text/event-stream'); s.end_headers(); s.wfile.write(b'event: response.created\ndata: {"type":"response.created","response":{"id":"r"}}\n\n'); return
        s.send_response(500); s.end_headers(); s.wfile.write(b'{"error":{"message":"test failure"}}')
    m.srv.RequestHandlerClass.do_POST=post
    c=re.sub(r'(request|stream)_max_retries=0\n','',open(h+'/config.toml').read()); assert '_max_retries' not in c; open(h+'/config.toml','w').write(c)
    t0=time.time(); p=subprocess.run(BINS[v]+['--dangerously-bypass-hook-trust','exec','go'],cwd=w,env=env(h),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=100)
    r={'codex':v,'case':case+', default retries','sec':round(time.time()-t0,1),'exit':p.returncode,'requests':m.n,'hooks':[(x['hook_event_name'],x.get('status'),x.get('attempt_number')) for x in rows(b+'/hook.log')]}; clean(b,m); return r
def text(raw): 
    t=re.sub(rb'\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)',b'',raw); t=re.sub(rb'\x1b\[\d*;?\d*H',b'\n',t); t=re.sub(rb'\x1b\[\d*C',b' ',t); return re.sub(r'\s*\n\s*','\n',re.sub(rb'\x1b[\[(][0-9;?<>=]*[A-Za-z]',b'',t).decode(errors='ignore'))
def review(v):
    m=Model([]); b,h,w=new(m,tables=HK); open(b+'/h.sh','w').write(LOGH.replace('BASE',b)); t=Term(BINS[v],w,env(h)); time.sleep(6); a=text(t.buf); k=len(t.buf)
    t.close(); clean(b,m); return f'=== {v}, start screen\n{a[-1500:]}\n'.replace(b,'BASE')
def hooks_list(v):
    m=Model([]); b,h,w=new(m,tables=HK); open(b+'/h.sh','w').write(LOGH.replace('BASE',b)); t=Term(BINS[v]+['--dangerously-bypass-hook-trust'],w,env(h)); t.until(lambda:b'shortcuts' in t.buf,20); time.sleep(2); k=len(t.buf); t.key('/hooks'); time.sleep(1); t.key('\r'); time.sleep(3); a=text(t.buf[k:])
    t.close(); clean(b,m); return f'=== {v}, /hooks\n{a[-1800:]}\n'.replace(b,'BASE')
if __name__=='__main__':
    with ThreadPoolExecutor(6) as ex,open('varsayilan.jsonl','w') as f:
        s=[ex.submit(g,v) for g in(review,hooks_list) for v in BINS]
        for r in ex.map(retry,[(v,c) for _ in range(3) for v in BINS for c in('server error 500','connection closed','answer breaks off')]): f.write(json.dumps(r)+'\n'); print(r,flush=True)
    open('ekran.txt','w').write('\n'.join(x.result() for x in s))

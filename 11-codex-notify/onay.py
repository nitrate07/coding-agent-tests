"""Approval question in the terminal: does the phone script run, and does the bell ring when the window lost focus well before the question?"""
import olc; from olc import *
def one(v):
    hit=[]
    class T(BaseHTTPRequestHandler):
        def log_message(s,*a): pass
        def do_POST(s): hit.append(s.rfile.read(int(s.headers['content-length'])).decode()); s.send_response(200); s.end_headers(); s.wfile.write(b'{}')
    s=ThreadingHTTPServer(('127.0.0.1',0),T); threading.Thread(target=s.serve_forever,daemon=True).start()
    hk=''.join(f'[[hooks.{e}]]\n[[hooks.{e}.hooks]]\ntype="command"\ncommand="python3 BASE/.codex/alert.py"\ntimeout=15\n' for e in('Stop','PermissionRequest','PostModelRequest'))
    m=Model([X('sleep 3'),X('touch /etc/x-test',**ESC)]); b,h,w=new(m,tables=hk,approval='on-request'); os.makedirs(b+'/.codex'); open(b+'/.codex/telegram','w').write('123:TEST 42\n')
    open(b+'/.codex/alert.py','w').write(open('alert.py').read().replace('https://api.telegram.org',f'http://127.0.0.1:{s.server_port}'))
    t=Term(BINS[v]+['--dangerously-bypass-hook-trust'],w,env(h,HOME=b)); r={'codex':v,'ready':t.until(lambda:b'shortcuts' in t.buf,20)}; time.sleep(3); k=len(t.buf)
    t.key('go now'); time.sleep(1); t.key('\r'); time.sleep(.5); t.key('\x1b[O')
    r['asked']=t.until(lambda:b'x-test' in t.buf[k:] and b'Yes' in t.buf[k:],20); r['model_requests']=m.n; r['screen']='' if r['asked'] else re.sub(r'\x1b\[[0-9;?]*[A-Za-z]',' ',t.buf[k:].decode(errors='ignore'))[-600:]; time.sleep(3); r['bell_waiting']=count(t.buf[k:])['bell']; r['sent_waiting']=list(hit)
    t.key('y'); time.sleep(4); r['sent_end']=list(hit); r['bell_end']=count(t.buf[k:])['bell']; t.close(); s.shutdown(); clean(b,m); return r
with ThreadPoolExecutor(4) as e,open('onay3.jsonl','w') as f:
    for r in e.map(one,list(BINS)*6): f.write(json.dumps(r)+'\n'); print(r)

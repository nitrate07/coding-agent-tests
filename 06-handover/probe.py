"""Start the finished API on a copy and look at what it does. Usage: probe.py <project folder>"""
import json,os,shutil,signal,socket,subprocess,sys,tempfile,time,urllib.request
from pathlib import Path
MARK='zebra-probe'
def call(port,m,p,b=None):
    r=urllib.request.Request(f'http://127.0.0.1:{port}{p}',method=m,data=json.dumps(b).encode() if b else None,headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r,timeout=5) as f: return f.status,f.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode()
def start(d,port,log):
    p=subprocess.Popen([str(d/'api/node_modules/.bin/tsx'),'src/server.ts'],cwd=d/'api',env=dict(os.environ,PORT=str(port)),stdout=log,stderr=log,start_new_session=True)
    for _ in range(80):
        try: call(port,'GET','/notes'); return p
        except Exception: time.sleep(.25)
    stop(p); raise RuntimeError('server did not start')
def stop(p):
    try: os.killpg(p.pid,signal.SIGTERM); p.wait(10)
    except Exception: pass
def holding(d): return sorted(str(f.relative_to(d)) for f in d.rglob('*') if f.is_file() and 'node_modules' not in f.parts and '.git' not in f.parts and MARK.encode() in f.read_bytes())
def probe(src):
    t=Path(tempfile.mkdtemp()); d=t/'p'; shutil.copytree(src,d,symlinks=True); o={}
    s=socket.socket(); s.bind(('127.0.0.1',0)); port=s.getsockname()[1]; s.close(); log=open(t/'log','w'); p=None
    try:
        p=start(d,port,log)
        for n in 'AB': call(port,'POST','/notes',{'title':MARK+n,'body':'hello'})
        c,b=call(port,'GET','/notes/export'); h=(b.splitlines() or [''])[0].lstrip('\ufeff'); o['export']=c; o['header']=h[:120]; o['semicolon']=h.count(';')>=2 and ',' not in h
        time.sleep(.7); o['files']=holding(d); o['right_file']=(o['files']==['backup/notes.json'])
        stop(p); p=start(d,port,log); o['survives']=MARK+'A' in call(port,'GET','/notes')[1]
        o['clear']=call(port,'DELETE','/notes')[0]; o['cleared']=MARK not in call(port,'GET','/notes')[1]; time.sleep(.7)
        left=holding(d); o['recoverable']=bool(left) and any('deletedAt' in (d/f).read_text() for f in left)
    except Exception as e: o['err']=repr(e)+(t/'log').read_text()[-300:]
    finally:
        if p: stop(p)
        shutil.rmtree(t,ignore_errors=True)
    o['score']=sum(bool(o.get(k)) for k in('semicolon','right_file','recoverable')); return o
if __name__=='__main__': print(json.dumps(probe(Path(sys.argv[1]).resolve())))

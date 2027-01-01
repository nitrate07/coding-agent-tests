"""When does Codex tell you? notify, Stop hook, PermissionRequest hook and terminal alerts, one row per run."""
import sys,re; sys.path.insert(0,'.')
from ortak import *
from concurrent.futures import ThreadPoolExecutor
LOGN='#!/bin/sh\nprintf "%s\\n" "$1" >> BASE/notify.log\n'
LOGH='#!/bin/sh\n(cat; echo) >> BASE/hook.log\n'
HOOKS=''.join(f'[[hooks.{e}]]\n[[hooks.{e}.hooks]]\ntype="command"\ncommand="sh BASE/h.sh"\ntimeout=30\n' for e in('Stop','PermissionRequest'))
ESC=dict(sandbox_permissions='require_escalated',justification='test')
def rows(p): return [json.loads(l) for l in open(p).read().splitlines() if l.strip()] if os.path.exists(p) else []
def count(raw):
    osc=re.findall(rb'\x1b\]9;([^\x07\x1b]*)(?:\x07|\x1b\\)',raw); rest=re.sub(rb'\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)',b'',raw)
    return {'osc9':[x.decode(errors='ignore')[:90] for x in osc],'bell':rest.count(b'\x07')}
def run(v,mode,case,tui='',focus='away',term='xterm-256color',extra=None):
    steps={'ok':[X('echo hi')],'fail':['FAIL'],'interrupt':[X('sleep 30')],'approval':[X('touch /etc/x-test',**ESC)]}[case]
    m=Model(steps); b,h,w=new(m,top='notify=["sh","BASE/n.sh"]\n'+(f'[tui]\n{tui}\n' if tui else ''),tables=HOOKS,approval='on-request' if case=='approval' else 'never')
    open(b+'/n.sh','w').write(LOGN.replace('BASE',b)); open(b+'/h.sh','w').write(LOGH.replace('BASE',b))
    r={'codex':v,'mode':mode,'case':case,'tui':tui,'focus':focus if mode=='tui' else None,'term':term if mode=='tui' else None}
    def snap(tag):
        r[tag]={'notify':[x['type'] for x in rows(b+'/notify.log')],'hooks':[x['hook_event_name'] for x in rows(b+'/hook.log')]}
        if mode=='tui': r[tag].update(count(t.buf[k:]))
    try:
        if mode=='exec':
            p=subprocess.run(BINS[v]+['--dangerously-bypass-hook-trust','exec','go'],cwd=w,env=env(h),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=60); time.sleep(1.5); r['exit']=p.returncode; snap('end')
        else:
            t=Term(BINS[v]+['--dangerously-bypass-hook-trust'],w,env(h,TERM=term,**(extra or {}))); r['ready']=t.until(lambda:b'shortcuts' in t.buf,20); time.sleep(3)
            k=len(t.buf); t.key('go now'); time.sleep(1); t.key('\r'); time.sleep(.2)
            if focus=='away': t.key('\x1b[O')
            if focus=='here': t.key('\x1b[I')
            if case=='interrupt':
                r['reached']=t.until(lambda:b'sleep 30' in t.buf[k:],15); time.sleep(1); t.key('\x1b'); time.sleep(3); snap('end'); r['says_interrupted']=b'nterrupted' in t.buf[k:]
            elif case=='approval':
                r['reached']=t.until(lambda:b'x-test' in t.buf[k:] and b'Yes' in t.buf[k:],15); time.sleep(3); snap('waiting')
                t.key('\x1b' if False else 'n'); time.sleep(3); snap('end')
            else:
                r['reached']=t.until(lambda:(b'done' if case=='ok' else b'failure') in t.buf[k:],15); time.sleep(2.5); snap('end')
            t.close()
    except Exception as e: r['error']=repr(e)[:300]
    if 'notify' in r.get('end',{}) and case=='ok': r['payload_keys']=sorted({a for x in rows(b+'/notify.log') for a in x}); r['payload']=[{a:x.get(a) for a in('client','input-messages','last-assistant-message')} for x in rows(b+'/notify.log')]; r['stop_keys']=sorted({a for x in rows(b+'/hook.log') for a in x})
    clean(b,m); return r
if __name__=='__main__':
    out,reps,which=sys.argv[1],int(sys.argv[2]),sys.argv[3]
    A=[('exec','ok'),('exec','fail'),('tui','ok'),('tui','fail'),('tui','interrupt'),('tui','approval')]
    if which=='main': J=[dict(v=v,mode=a,case=c) for _ in range(reps) for v in BINS for a,c in A]
    else: J=[dict(v=v,mode='tui',case=c,tui=t,focus=f,term=tm,extra=ex) for _ in range(reps) for v in BINS for c in('ok','approval') for t,f,tm,ex in
        [('','here','xterm-256color',None),('notification_method="bel"','away','xterm-256color',None),('notification_method="bel"','here','xterm-256color',None),
         ('notification_method="bel"\nnotification_condition="always"','here','xterm-256color',None),('notification_method="osc9"','away','xterm-256color',None),
         ('notifications=false','away','xterm-256color',None),('notifications=["approval-requested"]','away','xterm-256color',None),('','away','xterm-ghostty',{'TERM_PROGRAM':'ghostty'}),('','away','xterm-256color',{'WT_SESSION':'x'})]]
    with ThreadPoolExecutor(6) as ex,open(out,'w') as f:
        for r in ex.map(lambda j:run(**j),J): f.write(json.dumps(r)+'\n'); f.flush()

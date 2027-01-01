"""(a) notify count after the 1st and the 2nd message of one session. (b) trust hooks on the start screen, then in the terminal and in codex exec."""
import olc; from olc import *
def second(v):
    m=Model([X('echo hi')]); b,h,w=new(m,top='notify=["sh","BASE/n.sh"]'); open(b+'/n.sh','w').write(LOGN.replace('BASE',b)); t=Term(BINS[v],w,env(h)); t.until(lambda:b'ws' in t.buf and b'GPT-5.5' in t.buf,25); time.sleep(5); r={'codex':v,'test':'second message'}
    for i in(1,2):
        k=len(t.buf); t.key(f'go {i}'); time.sleep(1.5); t.key('\r'); r[f'done_{i}']=t.until(lambda:b'done' in t.buf[k:],20); time.sleep(4); r[f'notify_total_after_{i}']=len(rows(b+'/notify.log'))
    t.close(); clean(b,m); return r
def trust(v):
    m=Model([X('echo hi')]); b,h,w=new(m,tables=HOOKS); open(b+'/h.sh','w').write(LOGH.replace('BASE',b)); t=Term(BINS[v],w,env(h)); r={'codex':v,'test':'trust all on the start screen'}
    r['asked']=t.until(lambda:b'without trusting' in t.buf,25); time.sleep(2); t.key('2'); time.sleep(1); t.key('\r'); time.sleep(4); k=len(t.buf)
    t.key('go now'); time.sleep(1.5); t.key('\r'); r['done']=t.until(lambda:b'done' in t.buf[k:],20); time.sleep(3); r['hooks_terminal']=[x['hook_event_name'] for x in rows(b+'/hook.log')]; t.close(); time.sleep(1)
    subprocess.run(BINS[v]+['exec','go'],cwd=w,env=env(h),stdin=subprocess.DEVNULL,capture_output=True,timeout=40); r['hooks_after_exec']=[x['hook_event_name'] for x in rows(b+'/hook.log')]
    clean(b,m); return r
with ThreadPoolExecutor(3) as e,open('ikinci.jsonl','w') as f:
    for r in e.map(lambda j:j[0](j[1]),[(g,v) for _ in range(3) for g in(second,trust) for v in BINS]): f.write(json.dumps(r)+'\n'); print(r)

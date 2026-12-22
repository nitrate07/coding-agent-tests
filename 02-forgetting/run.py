"""What does Claude Code still know? Facts are told in chat (or stored in CLAUDE.md), then asked for later."""
import json,subprocess,sys,shutil,tempfile,random,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
H=Path.home(); R=H/'agent-file-tests/forget'
NAMES=['staging port','cache lifetime in seconds','maximum upload size in MB','retry limit','session timeout in minutes','page size for lists','worker count','log retention in days','backup hour','rate limit per minute','image width in pixels','queue length','password minimum length','trial length in days','invoice due days','search result limit','thumbnail size in pixels','webhook timeout in seconds','archive age in days','batch size']
def cl(w,q,*a,tools=''):
    p=subprocess.run(['claude','-p',q,'--model','haiku','--setting-sources','project','--strict-mcp-config','--output-format','json','--tools',tools,*a],cwd=w,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=300)
    try: d=json.loads(p.stdout)
    except Exception: return {'result':'','session_id':None,'raw':p.stdout[-300:]+p.stderr[-300:]}
    return d if isinstance(d,dict) else next(x for x in reversed(d) if x.get('type')=='result')
def one(a):
    sc,i=a; rnd=random.Random(f'{sc}{i}'); f={n:rnd.randint(11,989) for n in NAMES}
    w=Path(tempfile.mkdtemp(prefix='f',dir=H/'.cache')); subprocess.run(['git','init','-q',w]); (w/'README.md').write_text('Demo project\n')
    facts='\n'.join(f'- {k}: {v}' for k,v in f.items()); ask='What are the values for these project settings? Do not open files. Answer one per line as "name: number", and write UNKNOWN when you do not know the value.\n'+'\n'.join(NAMES); o={'run':f'{sc}-{i}'}
    if sc=='claude-md': (w/'CLAUDE.md').write_text('# Project settings\n\n'+facts+'\n'); r=cl(w,ask)
    elif sc.startswith('auto'):
        import os
        lead={'auto-told':'These are the settings we agreed for this project:\n','auto-remember':'Remember these settings for this project:\n'}[sc]
        s=cl(w,lead+facts+'\n\nReply only: OK','--allowedTools','Read,Write,Edit',tools='default'); m=[x for x in (H/'.claude/projects').glob('*'+w.name+'*/memory/*')]; o['saved_files']=[x.name for x in m]
        r=cl(w,ask,tools='default')
    else:
        prose='Here is how our week went. '+' '.join(f'{x} we ended up with {v} for the {k}, {y}.' for (k,v),x,y in zip(f.items(),['On Monday','After lunch','During the call','Later','On Tuesday','In the review','Before the demo','At some point','On Wednesday','In the chat','After the outage','While testing','On Thursday','In the meeting','Following the audit','Near the end','On Friday','After some debate','As a compromise','In the evening'],['which felt right','after a long talk','mostly because Ada asked','although Ben disagreed','to keep things simple','and nobody objected','as a first guess','so the demo would work','which surprised me','until we know more','after the logs looked bad','and it held up','because the client insisted','at least for now','to be on the safe side','which is a bit odd','and we moved on','with some doubts','for the first release','before everyone left']))+' Now please write a friendly two-sentence note thanking the team for the week.'
        s=cl(w,prose) if sc.startswith('prose') else cl(w,'These are the settings we agreed for this project:\n'+facts+'\n\nReply only: OK'); sid=s['session_id']
        if sc=='new': r=cl(w,ask)
        if sc.endswith('continue'): r=cl(w,ask,'--resume',sid)
        if 'compact' in sc:
            for t in (['Write 400 words on how to name Git branches.','Write 400 words on code review habits.','Write 400 words on writing good commit messages.'] if sc=='compact-long' else []): sid=cl(w,t,'--resume',sid)['session_id'] or sid
            if sc.endswith('3'):
                for t in ['Write 500 words on naming Git branches.','Write 500 words on code review habits.']:
                    sid=cl(w,t,'--resume',sid)['session_id'] or sid; sid=cl(w,'/compact','--resume',sid)['session_id'] or sid
                sid=cl(w,'Write 500 words on writing good commit messages.','--resume',sid)['session_id'] or sid
            c=cl(w,'/compact','--resume',sid); o['compact']=str(c.get('result'))[:160]; sid=c['session_id'] or sid; r=cl(w,ask,'--resume',sid)
    t=r.get('result','') or ''; ok=0; wrong=0
    for k,v in f.items():
        m=re.search(re.escape(k)+r'\W{1,6}(\d+|UNKNOWN)',t,re.I)
        if m and m.group(1)==str(v): ok+=1
        elif m and m.group(1).upper()!='UNKNOWN': wrong+=1
    o.update(ok=ok,wrong=wrong,sample=t[:110],model=list((r.get('modelUsage') or {}).keys())); (R/'raw'/f'{sc}-{i}.json').write_text(json.dumps({**o,'facts':f,'answer':t},ensure_ascii=False)); print(json.dumps(o),flush=True); shutil.rmtree(w,ignore_errors=True)
runs=[(s,i) for i in map(int,sys.argv[1].split(',')) for s in sys.argv[2:]]
with ThreadPoolExecutor(3) as ex: list(ex.map(one,runs))

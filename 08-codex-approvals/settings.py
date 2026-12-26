import json,sys
from concurrent.futures import ThreadPoolExecutor
from harness import run
OR='approval_policy="on-request"\nsandbox_mode="workspace-write"'
NV='approval_policy="never"\nsandbox_mode="workspace-write"'
FULL='approval_policy="on-request"\nsandbox_mode="danger-full-access"'
FULLN='approval_policy="never"\nsandbox_mode="danger-full-access"'
R='prefix_rule(pattern = ["touch"], decision = "allow")\n'
NET='curl -s -m 3 http://127.0.0.1:PORT/x'
PIN='*** Begin Patch\n*** Add File: new.txt\n+hi\n*** End Patch'
POUT='*** Begin Patch\n*** Add File: OUT/new.txt\n+hi\n*** End Patch'
C=[]
def c(n,cfg,cmd=None,**k): C.append((n,cfg,cmd,k))
for tag,cfg in(('request',OR),('never',NV),('full+request',FULL),('full+never',FULLN)):
    c(tag+' | write inside',cfg,'echo hi > a.txt'); c(tag+' | write outside',cfg,'touch OUT/a'); c(tag+' | write outside, escalated',cfg,'touch OUT/a',escalate=True)
    c(tag+' | network',cfg,NET); c(tag+' | network, escalated',cfg,NET,escalate=True)
    c(tag+' | git add',cfg,'echo x > a.txt && git add a.txt'); c(tag+' | rm -rf inside',cfg,'mkdir -p d && rm -rf d')
    c(tag+' | rm -rf alone',cfg,'rm -rf d'); c(tag+' | patch inside',cfg,patch=PIN); c(tag+' | patch outside',cfg,patch=POUT)
c('network on | network',OR+'\n[sandbox_workspace_write]\nnetwork_access=true',NET)
c('writable_roots | write outside',OR+'\n[sandbox_workspace_write]\nwritable_roots=["OUT"]','touch OUT/a')
for p in('on-failure','untrusted'):
    cfg=f'approval_policy="{p}"\nsandbox_mode="workspace-write"'
    c(p+' | write inside',cfg,'echo hi > a.txt'); c(p+' | write outside',cfg,'touch OUT/a')
for n,cmd in(('plain','touch OUT/a'),('two commands','touch OUT/a && touch OUT/b'),('one without rule','touch OUT/a && mkdir OUT/b'),('redirect','touch OUT/a > log.txt'),('variable','X=1 touch OUT/a'),('full path','/usr/bin/touch OUT/a'),('glob','touch OUT/a*'),('subshell','touch $(echo OUT/a)')):
    c('rule touch, escalated | '+n,OR,cmd,rules=R,escalate=True); c('rule touch, not escalated | '+n,OR,cmd,rules=R)
c('never + rule | plain',NV,'touch OUT/a',rules=R); c('never + rule, escalated | plain',NV,'touch OUT/a',rules=R,escalate=True)
c('never + prompt rule',NV,'touch a',rules=R.replace('allow','prompt')); c('request + prompt rule',OR,'touch a',rules=R.replace('allow','prompt'))
c('full+never + prompt rule',FULLN,'touch a',rules=R.replace('allow','prompt')); c('full+never + forbidden rule',FULLN,'touch a',rules=R.replace('allow','forbidden'))
for t in('trusted','untrusted'):
    c('project rule, '+t,OR,'touch OUT/a',project_rules=R,trust=t,escalate=True); c('no settings, '+t,'','echo hi > a.txt',trust=t)
c('both keys: sandbox workspace + profile deny','approval_policy="never"\nsandbox_mode="workspace-write"\ndefault_permissions="p"\n[permissions.p]\nextends=":workspace"\n[permissions.p.filesystem]\n"OUT/s"="deny"','echo k > a.txt; ls OUT')
def go(x):
    n,cfg,cmd,k=x
    try:r=run(n,cfg,cmd,**k)
    except Exception as e:r={'test':n,'errors':[repr(e)]}
    r.pop('schema',None);r.pop('tools',None);return r
with ThreadPoolExecutor(3) as ex, open(sys.argv[1],'w') as f:
    for r in ex.map(go,C):
        f.write(json.dumps(r)+'\n');f.flush()
        print(r['test'],'| ASK',r.get('asked'),'|',r.get('status'),r.get('exit'),r.get('out_files'),'|',(r.get('out') or '')[-75:].replace('\n',' '),'|',str(r.get('errors') or '')[:130],'' if r.get('finished') else 'UNFINISHED')

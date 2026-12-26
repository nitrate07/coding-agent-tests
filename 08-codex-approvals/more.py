import json,os,sys,tempfile,shutil,subprocess
from concurrent.futures import ThreadPoolExecutor
from harness import run,ROOT
OR='approval_policy="on-request"\nsandbox_mode="workspace-write"'; NV=OR.replace('on-request','never'); FULL='approval_policy="on-request"\nsandbox_mode="danger-full-access"'
G=''.join(f'prefix_rule(pattern = ["git", "{x}"], decision = "allow")\n' for x in('add','commit'))
RM='prefix_rule(pattern = ["rm", "-rf", "dist"], decision = "allow")\n'
CM='git add -A && git -c user.name=t -c user.email=t@t commit -qm x'
P='default_permissions="p"\n[permissions.p]\nextends=":workspace"\n[permissions.p.filesystem]\n"WS/s"="deny"'
def show(r): 
    return json.dumps({k:r.get(k) for k in('test','asked','status','exit','errors','rules_after')})+' '+str(r.get('out'))[-130:].replace('\n',' ')+' '+json.dumps([a[1] for a in r.get('ask',[])])[:700]
def one(n,cfg,cmd,**k): return [run(n,cfg,cmd,**k)]
def kept(n,cfg,cmds,pre=None,cfg2=None,**k):
    b=tempfile.mkdtemp(prefix='k-',dir=ROOT); os.makedirs(b+'/ws')
    if pre: open(b+'/ws/'+pre,'w').write('SECRET-MADE-UP\n')
    o=[run(f'{n} #{i+1}',cfg,c,keep=b,**k) for i,c in enumerate(cmds)]; e=open(b+'/err.txt').read()[-400:]
    if o[-1].get('errors'): o[-1]['stderr']=e
    shutil.rmtree(b); return o
def amend(p):
    a=p.get('proposedExecpolicyAmendment'); return {'acceptWithExecpolicyAmendment':{'execpolicy_amendment':a}} if a else 'accept'
A='prefix_rule(pattern = ["git", ["add", "commit"]], decision = "allow")\nprefix_rule(pattern = ["git", "push"], decision = "prompt")\n'
J=[]
for t,c in(('request',OR),('never',NV)):
    J.append(lambda t=t,c=c:kept(t+' + article git rules',c,['echo x > a.txt','git add a.txt','git commit -qm x','git push origin main'],rules=A))
J+=[lambda:one('full+request: rm -r dir',FULL,'mkdir d && rm -r d'),lambda:one('full+request + rm rule: rm -rf dist',FULL,'rm -rf dist',rules=RM),
 lambda:one('full+request + rm rule: rm -rf other',FULL,'rm -rf other',rules=RM),lambda:one('request: rm -rf dist',OR,'rm -rf dist'),lambda:one('never: rm -rf dist',NV,'rm -rf dist'),
 lambda:one('on-failure | write outside, escalated',OR.replace('on-request','on-failure'),'touch OUT/a',escalate=True),
 lambda:one('request | write to /tmp',OR,'touch /tmp/nx-codex-test-$$ && rm /tmp/nx-codex-test-$$')]
with ThreadPoolExecutor(3) as ex, open(sys.argv[1],'w') as f:
    for rs in ex.map(lambda j:j(),J):
        for r in rs: r.pop('schema',None);r.pop('tools',None);f.write(json.dumps(r)+'\n');print(r['test'],'| ASK',r.get('asked'),r.get('status'),r.get('exit'),str(r.get('errors') or '')[:330],'| RULES',(r.get('rules_after') or '').replace(ROOT,'')[:260] if 'save' in r['test'] else '','|',(r.get('out') or '')[-60:].replace(chr(10),' '))

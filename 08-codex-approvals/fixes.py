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
J=[
 lambda:kept('save, agent suggests short prefix',OR,['touch OUT/a','touch OUT/b'],escalate=True,answer=amend,prefix=['touch']),
 lambda:kept('save, agent suggests git',OR,['git add -A','git commit --allow-empty -qm x'],escalate=True,answer=amend,prefix=['git']),

 lambda:kept('never + git rules',NV,['echo x > a.txt','git add a.txt','git commit -qm x','git log --oneline | head -3'],rules=G),
 lambda:kept('never, no rules',NV,['echo x > a.txt','git add a.txt']),
 lambda:one('request + rm rule: rm -rf dist',OR,'rm -rf dist',rules=RM), lambda:one('never + rm rule: rm -rf dist',NV,'rm -rf dist',rules=RM),
 lambda:one('request + rm rule: rm -rf other',OR,'rm -rf other',rules=RM), lambda:one('request: rm file',OR,'touch f && rm f'), lambda:one('request: rm -r dir',OR,'mkdir d && rm -r d'), lambda:one('never: rm -r dir',NV,'mkdir d && rm -r d'),
 lambda:kept('save: touch',OR,['touch OUT/a','touch OUT/a','touch OUT/b'],escalate=True,answer=amend),
 lambda:kept('save: compound',OR,['touch OUT/a && ls OUT','touch OUT/a && ls OUT'],escalate=True,answer=amend),
 lambda:kept('save: redirect',OR,['touch OUT/a > log.txt','touch OUT/a > log.txt','touch OUT/b > log.txt'],escalate=True,answer=amend),
 lambda:kept('profile only',P,['cat s'],pre='s'), lambda:kept('profile + never',f'approval_policy="never"\n{P}',['cat s'],pre='s'),
 lambda:kept('profile + sandbox_mode',NV+'\n'+P,['cat s'],pre='s'),
 lambda:kept('untrusted policy',OR.replace('on-request','untrusted'),['true']),
 lambda:one('untrusted project + rule',OR,'touch a',rules='prefix_rule(pattern = ["touch"], decision = "allow")\n',trust='untrusted'),
 lambda:one('untrusted project: ls',OR,'ls',trust='untrusted'), lambda:one('untrusted project: touch',OR,'touch a',trust='untrusted'),
 lambda:one('no config, untrusted: approval',"",'touch a',trust='untrusted')]
with ThreadPoolExecutor(3) as ex, open(sys.argv[1],'w') as f:
    for rs in ex.map(lambda j:j(),J):
        for r in rs: r.pop('schema',None);r.pop('tools',None);f.write(json.dumps(r)+'\n');print(r['test'],'| ASK',r.get('asked'),r.get('status'),r.get('exit'),str(r.get('errors') or '')[:330],'| RULES',(r.get('rules_after') or '').replace(ROOT,'')[:260] if 'save' in r['test'] else '','|',(r.get('out') or '')[-60:].replace(chr(10),' '))

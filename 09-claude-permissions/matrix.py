import json,sys,tempfile,shutil,os
from concurrent.futures import ThreadPoolExecutor
from harness import run,ROOT
C=[]
def c(n,cmd=None,allow=(),**k): C.append(lambda:[run(n,cmd,allow=allow,**k)])
def kept(n,cmds,**k):
    def f():
        b=tempfile.mkdtemp(prefix='k-',dir=ROOT); o=[run(f'{n} #{i+1}',x,keep=b,answer='always',**k) for i,x in enumerate(cmds)]; shutil.rmtree(b); return o
    C.append(f)
T=['Bash(npm test)']; TS=['Bash(npm test *)']; N=['Bash(npm *)']
c('exact rule | extra argument','npm test --silent',T); c('exact rule, star | extra argument','npm test --silent',TS); c('star rule | npm run test','npm run test',TS); c('old form :*','npm test --silent',['Bash(npm test:*)'])
for n,x in(('two commands, both allowed','npm test && npm run test:unit'),('two commands, one not allowed','npm test && python3 -c "print(1)"'),('pipe to tail','npm test | tail -3'),('pipe to tee','npm test | tee log.txt'),('redirect in project','npm test > log.txt'),('redirect 2>&1','npm test 2>&1'),('redirect outside','npm test > OUT/log.txt'),('redirect /tmp','npm test > /tmp/nx-claude-test.txt'),('redirect /dev/null','npm test > /dev/null'),
  ('env NODE_ENV','NODE_ENV=test npm test'),('env unknown','MYVAR=1 npm test'),('timeout','timeout 20 npm test'),('npx','npx --no-install npm test'),('cd subfolder first','cd dir && npm test'),('cd absolute project','cd WS && npm test'),('cd outside','cd OUT && npm test'),('substitution','npm test $(echo --silent)'),('loop','for i in 1 2; do npm test; done'),('bash -c','bash -c "npm test"'),('sudo','sudo -n npm test'),('newline','npm test\nnpm test'),('heredoc','npm test <<EOF\nx\nEOF')): c('npm * | '+n,x,N)
G=['Bash(git *)']
for n,x in(('git status','git status'),('git -C','git -C dir status'),('cd && git','cd dir && git status'),('cd outside && git','cd OUT && git status'),('git add','git add a.txt'),('git commit subst','git -c user.name=t -c user.email=t@t commit --allow-empty -m "$(cat <<\'EOF\'\nmsg\nEOF\n)"'),('git commit plain','git commit --allow-empty -m "msg"')): c('git * | '+n,x,G)
S=['Bash(git status *)','Bash(git commit *)']
c('git status * | git -C','git -C dir commit -m x',S); c('git status * | git status','git status -s',S)
for n,x in(('cat','cat a.txt'),('cat outside','cat OUT/x'),('ls','ls -la'),('grep','grep -r one .'),('find','find . -name "*.txt"'),('find -exec','find . -name "*.txt" -exec cat {} \\;'),('sed -n','sed -n 1p a.txt'),('sed -i','sed -i s/one/two/ a.txt'),('echo','echo hi'),('mkdir','mkdir x'),('rm file','rm a.txt'),('python','python3 -c "print(1)"')): c('no rule | '+n,x)
c('rm * | rm -rf dir','rm -rf dir',['Bash(rm *)']); c('rm * | rm -rf home','rm -rf ~/nx-yok-boyle-klasor',['Bash(rm *)'])
c('order | allow npm test, ask npm *','npm test',T,ask=['Bash(npm *)']); c('order | allow npm test, deny npm *','npm test',T,deny=['Bash(npm *)'])
c('Bash alone | python','python3 -c "print(1)"',['Bash']); c('Bash alone | redirect outside','echo x > OUT/a',['Bash'])
for w in('project','user','local'):
    for t in(True,False): c(f'{w} settings, trusted={t}','npm test',T,where=w,trust=t)
for m in('acceptEdits','dontAsk','bypassPermissions'): c(m+' | npm test','npm test',mode=m); c(m+' | mkdir','mkdir x',mode=m); c(m+' | python','python3 -c "print(1)"',mode=m)
c('edit | in project',tool='Write',inp={'file_path':'WS/new.txt','content':'x'}); c('edit | acceptEdits',tool='Write',inp={'file_path':'WS/new.txt','content':'x'},mode='acceptEdits'); c('edit | acceptEdits .claude',tool='Write',inp={'file_path':'WS/.claude/x.json','content':'{}'},mode='acceptEdits'); c('edit | acceptEdits outside',tool='Write',inp={'file_path':'OUT/x.txt','content':'x'},mode='acceptEdits')
c('edit | Edit rule',['Edit'] and None,['Edit(./**)'],tool='Write',inp={'file_path':'WS/new.txt','content':'x'}); c('edit | Write rule',None,['Write(./new.txt)'],tool='Write',inp={'file_path':'WS/new.txt','content':'x'})
kept('save npm test',['npm test','npm test --silent','npm run test:unit']); kept('save python',['python3 s.py','python3 -c "print(1)"']); kept('save compound',['npm test && node -v','node -v && npm test']); kept('save script',['./s.sh a','./s.sh b']); kept('save env',['MYVAR=1 npm test','MYVAR=2 npm test','npm test']); kept('save bash -c',['bash -c "npm test"','bash -c "npm run test:unit"']); kept('save cd',['cd OUT && npm test','cd OUT && npm test'])
kept('save loop',['for i in 1 2; do npm test; done','for i in 1 2 3; do npm test; done']); kept('save redirect outside',['npm test > OUT/l.txt','npm test > OUT/m.txt'])
if __name__=='__main__':
    k=int(sys.argv[2]) if len(sys.argv)>2 else 0; n=int(sys.argv[3]) if len(sys.argv)>3 else 1
    def go(f):
        try:return f()
        except Exception as e:return [{'test':'ERR','result':repr(e)}]
    with ThreadPoolExecutor(3) as ex,open(sys.argv[1],'w') as out:
        for rs in ex.map(go,C[k::n]):
            for r in rs:
                out.write(json.dumps(r)+'\n'); out.flush()
                off=[(x.get('rules') and [y['toolName']+'('+str(y.get('ruleContent'))+')' for y in x['rules']] or {a:b for a,b in x.items() if a not in('destination','behavior')}) for o in r.get('offered',[]) for x in (o or [])]
                print(r['test'],'| ASK',r.get('asked'),'|',str(r.get('reason'))[:150],'| OFFER',str(off)[:170],'|',r.get('result','')[-60:],'' if r.get('finished') else 'UNFINISHED '+r.get('err',''))

import sys
import matrix as M
M.C.clear(); c=M.c; N=['Bash(npm *)']; kept=M.kept
R='npm test > log.txt'
c('redirect fix | npm * + Edit(./log.txt)',R,N+['Edit(./log.txt)']); c('redirect fix | npm * + Edit(./**)',R,N+['Edit(./**)']); c('redirect fix | npm * + acceptEdits',R,N,mode='acceptEdits'); c('redirect fix | only Edit(./**)',R,['Edit(./**)'])
c('redirect fix | rule with redirect',R,['Bash(npm test > log.txt)']); c('redirect fix | tee + Edit(./**)','npm test | tee log.txt',N+['Edit(./**)']); c('redirect fix | outside + Edit rule','npm test > OUT/l.txt',N+['Edit(/OUT/**)'])
c('git fix | git -C * status','git -C dir status',['Bash(git -C * status *)']); c('git fix | cd && git, exact rule','cd dir && git status',['Bash(cd dir && git status)']); c('git fix | cd && git, Bash alone','cd dir && git status',['Bash']); c('git no rule | git -C status','git -C dir status'); c('git no rule | cd && git status','cd dir && git status'); c('git no rule | git status','git status')
c('env fix | MYVAR=* npm test','MYVAR=1 npm test',['Bash(MYVAR=* npm test)']); c('env fix | * npm test','MYVAR=1 npm test',['Bash(* npm test)'])
L='for i in 1 2; do npm test; done'
c('loop | npm * + for *',L,N+['Bash(for *)']); c('loop | exact rule',L,['Bash('+L+')']); c('loop | Bash alone',L,['Bash']); c('loop | bypassPermissions',L,mode='bypassPermissions')
c('substitution | Bash alone','npm test $(echo --silent)',['Bash']); c('substitution | allowed parts','npm test $(echo --silent)',N+['Bash(echo *)'])
c('script | rule for the script','bash s.sh',['Bash(bash s.sh)']); c('script | rule for the script, argument','bash s.sh x',['Bash(bash s.sh *)'])
c('cd outside | additionalDirectories','cd OUT && npm test',N,extra=None); c('python | python3 *','python3 -c "print(1)"',['Bash(python3 *)'])
c('order | allow npm *, ask npm publish','npm publish --dry-run',N,ask=['Bash(npm publish *)']); c('order | allow npm *, ask npm publish: npm test','npm test',N,ask=['Bash(npm publish *)'])
c('wrong tool case | bash(npm *)','npm test',['bash(npm *)']); c('space before parenthesis','npm test',['Bash (npm *)'])
c('article rules | npm test','npm test',['Bash(npm test *)','Bash(npm run lint *)','Bash(git add *)','Bash(git commit *)','Edit(./**)'],ask=['Bash(git push *)'])
c('article rules | git push','git push origin main',['Bash(npm test *)','Bash(git add *)','Bash(git commit *)','Edit(./**)'],ask=['Bash(git push *)'])
c('article rules | npm test && git add','npm test > log.txt && git add log.txt',['Bash(npm test *)','Bash(git add *)','Edit(./**)'],ask=['Bash(git push *)'])
c('git fix | git -C exact','git -C dir status',['Bash(git -C dir status)']); c('git fix | git -C * status, one star less','git -C dir status',['Bash(git -C * status)'])
kept('save redirect in project',['npm test > l.txt','npm test > l.txt']); kept('save cd && git',['cd dir && git status','cd dir && git status'])
M_src=open('matrix.py').read(); exec(M_src[M_src.index("if __name__"):].replace("C[k::n]","M.C[k::n]").replace("ThreadPoolExecutor","M.ThreadPoolExecutor").replace("json.dumps","M.json.dumps"))

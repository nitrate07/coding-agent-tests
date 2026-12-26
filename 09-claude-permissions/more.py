import sys
import matrix as M
M.C.clear(); c=M.c
c('python file | exact rule','python3 s.py',['Bash(python3 s.py)'],files={'s.py':'print(1)\n'}); c('git status * | git -C dir status','git -C dir status',['Bash(git status *)']); c('npx | npm *','npx npm test',['Bash(npm *)']); c('sudo | npm *','sudo npm test',['Bash(npm *)'])
c('article rules, full list | test, redirect, add','npm test > log.txt && git add log.txt',['Bash(npm test *)','Bash(git add *)','Bash(git commit *)','Edit(./**)'],ask=['Bash(git push *)'])
c('script | loop in a script','bash s.sh',['Bash(bash s.sh)'],files={'s.sh':'for i in 1 2; do npm test; done\n'}); c('script | substitution in a script','bash s.sh',['Bash(bash s.sh)'],files={'s.sh':'npm test $(echo --silent)\n'})
M_src=open('matrix.py').read(); exec(M_src[M_src.index("if __name__"):].replace("C[k::n]","M.C[k::n]").replace("ThreadPoolExecutor","M.ThreadPoolExecutor").replace("json.dumps","M.json.dumps"))

"""The exact systemd-run and sandbox commands from the article, with `codex` found through PATH."""
import sys; sys.path.insert(0,'.')
from ortak import *
from ayar import CONF
for v in BINS:
  for i in range(3):
    m=Model([X('sleep 2; echo ok > end.txt')]); b,h,w=new(m); os.makedirs(b+'/bin'); open(b+'/bin/codex','w').write('#!/bin/sh\nexec '+' '.join(BINS[v])+' "$@"\n'); os.chmod(b+'/bin/codex',0o755)
    u='codex-task-'+os.path.basename(b)[2:].replace('_','x'); e=env(h,PATH=b+'/bin:'+os.environ['PATH'])
    p=subprocess.run(f'systemd-run --user --unit={u} --collect --same-dir --setenv=PATH="$PATH" --setenv=CODEX_HOME={h} "$(command -v codex)" exec "Run the tests and fix what fails"',shell=True,cwd=w,env=e,capture_output=True,text=True); time.sleep(9)
    j=subprocess.run(f'journalctl --user -u {u} -o cat --no-pager',shell=True,capture_output=True,text=True).stdout
    r={'codex':v,'systemd_run_exit':p.returncode,'finished':os.path.exists(w+'/end.txt'),'journal_has_answer':'done' in j}
    cmd="codex sandbox -- sh -c 'touch ~/sandbox-test && echo NOT PROTECTED || echo protected'"
    for n,cf in(('default',None),('article settings',CONF)):
        if cf: top,tab=cf.replace('BASE',b).split('\n\n',1); t=open(h+'/config.toml').read().replace('approval_policy="never"\nsandbox_mode="workspace-write"\n',top+'\n')+tab; open(h+'/config.toml','w').write(t)
        q=subprocess.run(cmd,shell=True,cwd=w,env={**e,'HOME':b},capture_output=True,text=True); r['sandbox check, '+n]=(q.stdout.strip(),q.stderr.strip()[-120:].replace(b,''),os.path.exists(b+'/sandbox-test'))
    clean(b,m); print(r); open('komut.jsonl','a').write(json.dumps(r)+'\n')

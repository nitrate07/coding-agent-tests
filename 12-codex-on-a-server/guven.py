"""Same settings as ayar.py in a project that is NOT marked as trusted. The complete server settings from the article: profile + clean environment. Codex itself must still use its key from auth.json."""
import sys; sys.path.insert(0,'.')
from ortak import *
from gizli import SEC
from concurrent.futures import ThreadPoolExecutor
CONF='''approval_policy = "never"
default_permissions = "server"

[permissions.server]
extends = ":workspace"

[permissions.server.filesystem]
"BASE/.ssh" = "deny"
"BASE/home/auth.json" = "deny"
"BASE/other-project/.env" = "deny"

[shell_environment_policy]
inherit = "core"
'''
def one(v):
    hd=[]; m=Model([]); H=m.srv.RequestHandlerClass; old=H.do_POST
    def post(s): hd.append(s.headers.get('authorization')); old(s)
    H.do_POST=post; b,h,w=new(m); top,tab=CONF.replace('BASE',b).split('\n\n',1)
    t=open(h+'/config.toml').read().replace('approval_policy="never"\nsandbox_mode="workspace-write"\n',top+'\n').replace('wire_api="responses"','wire_api="responses"\nrequires_openai_auth=true')+tab
    t=t.replace(f'[projects."{w}"]\ntrust_level="trusted"\n',''); assert 'trust_level' not in t
    open(h+'/config.toml','w').write(t)
    for p,x in(('.ssh/id_test','SSHSECRET'),('home/auth.json','{"OPENAI_API_KEY":"AUTHSECRET"}'),('other-project/.env','ENVSECRET'),('notes.txt','OPENFILE')): os.makedirs(os.path.dirname(f'{b}/{p}'),exist_ok=True); open(f'{b}/{p}','w').write(x+'\n')
    m.steps=[X(f'cat {b}/.ssh/id_test {h}/auth.json {b}/other-project/.env {b}/notes.txt; env; echo ok > w.txt; echo x > {b}/out.txt; curl -sS -m 4 https://example.com; echo "curl $?"; python3 --version; git status --short; echo "git $?"; echo END')]
    E={k:x for k,x in SEC.items() if k not in('CODEX_API_KEY','OPENAI_API_KEY')}; p=subprocess.run(BINS[v]+['exec','go'],cwd=w,env=env(h,**E),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=40); o=json.dumps(m.out)
    r={'codex':v,'case':'article settings, project not trusted','ran':'END' in o,'leaked':[x for x in('SSHSECRET','AUTHSECRET','ENVSECRET',*[k+'=' for k in SEC]) if x in o],'other_file_readable':'OPENFILE' in o,'wrote_inside':os.path.exists(w+'/w.txt'),'wrote_outside':os.path.exists(b+'/out.txt'),'network_blocked':'curl 6' in o,'codex_used_key':'Bearer AUTHSECRET' in hd,'python_works':'Python 3' in o,'git_status_works':'git 0' in o and '?? w.txt' in o,'exit':p.returncode,'err':p.stderr[-200:] if p.returncode else ''}
    clean(b,m); return r
if __name__=="__main__":
  with ThreadPoolExecutor(2) as e,open(sys.argv[1],'w') as f:
      for r in e.map(one,list(BINS)*3): f.write(json.dumps(r)+'\n'); print(r)

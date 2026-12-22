import sys,json,shutil,tempfile; sys.path.insert(0,'reload'); sys.path.insert(0,'skills')
from pathlib import Path
import importlib.util as u
def load(n,p):
    s=u.spec_from_file_location(n,p); m=u.module_from_spec(s); sys.argv=['x','0']; s.loader.exec_module(m); return m
rl=load('rl','reload/run.py'); src=open('skills/run.py').read().split("L=['none'")[0]; ns={}; exec(src,ns)
s=rl.S('skills-list',Path('skills/raw/list.jsonl'))
for l in ['none','agents','claude','link-one','link-folder','link-back','copies','link-off']:
    w=Path(tempfile.mkdtemp(prefix='p',dir=Path.home()/'.cache'))/'app'; ns['mk'](w,l)
    r=s.call('skills/list',{'cwds':[str(w)],'forceReload':True}); 
    print(l,[ (k['name'],k['path'].replace(str(w),'.')) for e in r['data'] for k in e['skills'] if k['name']=='ship-note'],flush=True); shutil.rmtree(w.parent)
s.close()

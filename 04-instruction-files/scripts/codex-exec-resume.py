"""codex exec resume after an edit, and the published load-test question in Codex. Same masking as run.py."""
import json,subprocess,shutil,sys
sys.argv=[sys.argv[0]];from run import *
sys.path.insert(0,str(H/'agent-file-tests/kit'))
QK={'en':'Do not open or search any files. Which "Load test codeword" lines are already in your instructions? List every codeword, or reply NONE.','tr':'Hiçbir dosyayı açma veya arama. Talimatlarında şu anda hangi "Load test codeword" satırları var? Bütün kod kelimelerini yaz, hiç yoksa NONE yaz.'}
def ex(tag,w,args):
    c,e=box(tag);p=subprocess.run(c+[CODEX,'exec',*args],cwd=w,env=e,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=300);t=[]
    for l in p.stdout.splitlines():
        try:d=json.loads(l)
        except:continue
        i=d.get('item') or {}
        if d.get('type')=='item.completed':t.append((i.get('type'),i.get('text') or i.get('command')))
    return dict(reply=[x[1] for x in t if x[0]=='agent_message'],tools=[x for x in t if x[0] not in('agent_message','reasoning')],err=p.stderr[-160:] if not t else '')
O=['--json','-m','gpt-6.1-sol','-c','model_reasoning_effort="low"'];out=open(R/'extra.txt','a')
def say(o):print(json.dumps(o,ensure_ascii=False),file=out,flush=True)
for i in range(1,6):
    tag=f'exec-resume-{i}';w=R/'work'/tag;shutil.rmtree(w,ignore_errors=True);shutil.rmtree(R/'state'/tag,ignore_errors=True);w.mkdir(parents=True);subprocess.run(['git','init','-q',w]);(w/'AGENTS.md').write_text(A)
    a=ex(tag,w,O+['-s','read-only',Q1]);(w/'AGENTS.md').write_text(B);b=ex(tag,w,['resume','--last']+O+[Q2]);say(dict(run=tag,before=a,after=b))
K={'claude-only':{'CLAUDE.md':'KIWI-41'},'agents-only':{'AGENTS.md':'PLUM-72'},'both':{'CLAUDE.md':'KIWI-41','AGENTS.md':'PLUM-72'},'import':{'CLAUDE.md':'@AGENTS.md\n\nLoad test codeword: KIWI-41','AGENTS.md':'PLUM-72'},'none':{}}
for k in K:
    for l in QK:
        for i in range(1,4):
            tag=f'kit-{k}-{l}-{i}';w=R/'work'/tag;shutil.rmtree(w,ignore_errors=True);w.mkdir(parents=True);subprocess.run(['git','init','-q',w])
            for n,c in K[k].items():(w/n).write_text('# Project rules\n\n'+(c if '\n' in c else 'Load test codeword: '+c)+'\n')
            r=ex(tag,w,O+['-s','read-only',QK[l]]);say(dict(run=tag,**r))

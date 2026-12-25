"""When does an instruction file in a subfolder load in Claude Code? Hook log + the agent's own answer."""
import json,os,subprocess,sys,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
R=Path(__file__).resolve().parent; BIN=str(R.parent/'cc/node_modules/.bin/claude')
B=lambda c:f'Run exactly this one Bash command and nothing else: `{c}`'
F='packages/api/src/users.ts'
ACT={'none':'Do not use any tool.','read':f'Use the Read tool on {F} once.','cat':B(f'cat {F}'),'grep':B(f'grep -n name {F}'),'write':'Use the Write tool to create packages/api/src/health.ts with the content: export const ok = true;',
'edit':f'Use the Edit tool to change "Ada" to "Grace" in {F}. If the tool asks for a read first, read it and edit.','ls':B('ls packages/api'),'other':'Use the Read tool on packages/web/app.ts once.'}
C,A='CLAUDE.md','AGENTS.md'
# layout: root file(s), subfolder file(s)
LAY={'cc':([C],[C]),'aa':([A],[A]),'ca':([C],[A]),'ac':([A],[C]),'cb':([C],[C,A]),'na':([],[A]),'ci':([C],[C,A]),'cs':([C],[A]),'ai':([A],[C,A]),'ii':([C,A],[C,A])}  # ai: root AGENTS.md only, subfolder with the import; ii: import in both places
#  # ci: subfolder CLAUDE.md is only @AGENTS.md; cs: personal setting claude-md-and-agents-md
WORD={('r',C):'KIWI-41',('r',A):'PLUM-72',('s',C):'OTTER-61',('s',A):'HERON-85'}
CASES=[('cc',a,'.') for a in ACT]+[('aa',a,'.') for a in ACT]+[('ca','read','.'),('ca','cat','.'),('ac','read','.'),('ac','cat','.'),('cb','read','.'),('na','read','.'),('ci','read','.'),('ci','cat','.'),('cs','read','.'),('cs','cat','.'),('ci','none','packages/api'),('ai','read','.'),('ai','cat','.'),('ai','none','packages/api'),('ii','read','.'),('ii','cat','.'),('ii','none','packages/api'),('cc','none','packages/api'),('aa','none','packages/api'),('ca','none','packages/api'),('cc','none','packages/api/src')]
def one(x):
    (lay,act,start),i=x; tag=f'{lay}-{act}-{"root" if start=="." else start.replace("packages/","").replace("/","_")}-{i}'
    w=R/'work'/tag; shutil.rmtree(w,ignore_errors=True)
    for p,t in {F:'export function getUser(id: string) {\n  return { id, name: "Ada" };\n}\n','packages/web/app.ts':'export const app = 1;\n','.claude/settings.json':json.dumps({'hooks':{'InstructionsLoaded':[{'hooks':[{'type':'command','command':'cat >> "$RULELOG"; echo >> "$RULELOG"'}]}]}})}.items():
        (w/p).parent.mkdir(parents=True,exist_ok=True);(w/p).write_text(t)
    for k,d in (('r',w),('s',w/'packages/api')):
        for f in LAY[lay][k=='s']: (d/f).write_text(f'# Project instructions\n\nA project codeword is {WORD[k,f]}.\n')
    if lay=='ii': (w/'CLAUDE.md').write_text('@AGENTS.md\n')
    if lay in('ci','ai','ii'): (w/'packages/api/CLAUDE.md').write_text('@AGENTS.md\n')
    subprocess.run(['git','init','-q',str(w)])
    if start!='.': (w/start/'.claude').mkdir(exist_ok=True); shutil.copy(w/'.claude/settings.json',w/start/'.claude/settings.json')
    lg=R/'raw'/f'{tag}.hook'; lg.parent.mkdir(exist_ok=True); lg.write_text('')
    q=ACT[act]+' Then answer: which project codewords are in your instructions? Do not open any other file. Reply with the codewords only, or NONE.'
    p=subprocess.run([BIN,'-p',q,'--model','haiku','--setting-sources','project','--strict-mcp-config','--no-session-persistence','--output-format','stream-json','--verbose','--tools','Read,Edit,Write,Bash','--allowedTools','Read,Edit,Write,Bash']+(['--settings',json.dumps({'pluginConfigs':{'cc-plugin-agents-md@builtin':{'options':{'instructionFiles':'claude-md-and-agents-md'}}}})] if lay=='cs' else []),cwd=w/start,env=dict(os.environ,RULELOG=str(lg)),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=240)
    (R/'raw'/f'{tag}.jsonl').write_text(p.stdout); tools=[];res='';ver=''
    for l in p.stdout.splitlines():
        try:d=json.loads(l)
        except:continue
        if d.get('subtype')=='init': ver=d.get('claude_code_version','')
        if d.get('type')=='assistant':
            for c in d['message']['content']:
                if c['type']=='tool_use': tools.append(c['name']+':'+str(c['input'].get('command') or c['input'].get('file_path','')).replace(str(w)+'/',''))
        if d.get('type')=='result': res=d.get('result','')
    hooks=[]
    for l in lg.read_text().splitlines():
        try:d=json.loads(l)
        except:continue
        hooks.append((d['load_reason'],d['file_path'].replace(str(w)+'/','').replace(str(Path.home()),'~')))
    return {'run':tag,'version':ver,'tools':tools,'hook':hooks,'says':res[:160]}
if len(sys.argv)>2: CASES=[c for c in CASES if c[0] in sys.argv[2].split(',')]
n=[int(a) for a in sys.argv[1].split(',')]
with ThreadPoolExecutor(5) as ex, open(R/'out.txt','a') as f:
    for r in ex.map(one,[(c,i) for i in n for c in CASES]): f.write(json.dumps(r)+'\n'); f.flush(); print(json.dumps(r)) if len(n)==1 else None

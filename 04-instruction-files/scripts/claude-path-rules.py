import json,os,subprocess,sys,shutil,itertools
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
R=Path.home()/'agent-file-tests/rules'
B=lambda c:f'Run exactly this one Bash command and nothing else: `{c}`'
ACT={'read':'Use the Read tool on src/api/users.ts once.','edit':'Use the Read tool is not needed first: run nothing else, but use the Edit tool to change "Ada" to "Grace" in src/api/users.ts. If the tool asks for a read first, read it and edit.',
'write':'Use the Write tool to create src/api/health.ts with the content: export const ok = true;','cat':B('cat src/api/users.ts'),'head':B('head -n 2 src/api/users.ts'),'sed-print':B("sed -n '1,2p' src/api/users.ts"),'grep':B('grep -n name src/api/users.ts'),
'cat-pipe':B('cat src/api/users.ts | head -n 2'),'cat-two':B('cat src/api/users.ts src/api/orders.ts'),'cd-cat':B('cd src/api && cat users.ts'),'sed-i':B("sed -i 's/Ada/Grace/' src/api/users.ts"),
'python-write':B("python3 -c \"open('src/api/users.ts','a').write('// ok')\""),'ls':B('ls src/api'),'control':'Use the Read tool on docs/notes.md once.'}
def one(a):
    n,i=a; w=R/'work'/f'{n}-{i}'; shutil.rmtree(w,ignore_errors=True); shutil.copytree(R/'base',w); lg=R/'raw'/f'{n}-{i}.hook'; lg.write_text('')
    q=ACT[n]+' Then answer: which project codewords are in your instructions? Do not open any other file. Reply with the codewords only, or NONE.'
    p=subprocess.run(['claude','-p',q,'--model','haiku','--setting-sources','project','--strict-mcp-config','--no-session-persistence','--output-format','stream-json','--verbose','--tools','Read,Edit,Write,Bash','--allowedTools','Read,Edit,Write,Bash'],cwd=w,env=dict(os.environ,RULELOG=str(lg)),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=240)
    (R/'raw'/f'{n}-{i}.jsonl').write_text(p.stdout); tools=[];res=''
    for l in p.stdout.splitlines():
        try:d=json.loads(l)
        except:continue
        if d.get('type')=='assistant':
            for c in d['message']['content']:
                if c['type']=='tool_use': tools.append(c['name']+':'+str(c['input'].get('command') or c['input'].get('file_path','')).replace(str(w)+'/',''))
        if d.get('type')=='result': res=d.get('result','')
    hooks=[]
    for l in lg.read_text().splitlines():
        try:d=json.loads(l)
        except:continue
        hooks.append((d['load_reason'],Path(d['file_path']).name,Path(d.get('trigger_file_path') or '').name))
    print(json.dumps({'run':f'{n}-{i}','tools':tools,'hook':hooks,'says':res[:120]}),flush=True)
runs=[(n,i) for i in map(int,sys.argv[1].split(',')) for n in (sys.argv[2:] or ACT)]
with ThreadPoolExecutor(3) as ex: list(ex.map(one,runs))

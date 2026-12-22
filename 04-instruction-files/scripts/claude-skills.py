import tempfile,json,os,subprocess,sys,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
H=Path.home(); R=H/'agent-file-tests/skills'
SK='---\nname: ship-note\ndescription: Writes the ship note for this project. Use when the user asks for a ship note.\n---\n\nReply with exactly this line and nothing else:\n\nCEDAR-4417 ship note ready\n'
def mk(w,l):
    shutil.rmtree(w,ignore_errors=True); w.mkdir(parents=True); (w/'README.md').write_text('Demo project\n')
    def real(d): (w/d/'ship-note').mkdir(parents=True); (w/d/'ship-note/SKILL.md').write_text(SK)
    if l in('agents','link-one','link-folder','copies','link-off'): real('.agents/skills')
    if l in('claude','copies','link-back'): real('.claude/skills')
    if l in('link-one','link-off'): (w/'.claude/skills').mkdir(parents=True); os.symlink('../../.agents/skills/ship-note',w/'.claude/skills/ship-note')
    if l=='link-folder': (w/'.claude').mkdir(); os.symlink('../.agents/skills',w/'.claude/skills')
    if l=='link-back': (w/'.agents').mkdir(); os.symlink('../.claude/skills',w/'.agents/skills')
    subprocess.run(['git','init','-q',w]); subprocess.run(['git','-C',w,'add','-A']); subprocess.run(['git','-C',w,'-c','user.name=t','-c','user.email=t@example.com','commit','-qm','x'])
    if l=='link-off':
        c=Path(str(w)+'-src'); shutil.rmtree(c,ignore_errors=True); w.rename(c); subprocess.run(['git','-c','core.symlinks=false','clone','-q',str(c),str(w)]); shutil.rmtree(c)
def one(a):
    l,tool,mode,i=a; tag=f'{l}-{tool}-{mode}-{i}'; w=Path(tempfile.mkdtemp(prefix='p',dir=H/'.cache'))/'app'; mk(w,l); lst=None;res='';tools=[]
    if tool=='claude':
        q='/ship-note' if mode=='call' else 'Please give me the ship note.'
        p=subprocess.run(['claude','-p',q,'--model','haiku','--setting-sources','project','--strict-mcp-config','--no-session-persistence','--output-format','stream-json','--verbose','--allowedTools','Skill,Read'],cwd=w,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=240)
        for x in p.stdout.splitlines():
            try:d=json.loads(x)
            except:continue
            if d.get('subtype')=='init': lst=[s for s in (d.get('skills') or [])+(d.get('slash_commands') or []) if 'ship-note' in str(s)]; lst=[(d.get('skills') or []).count('ship-note'),(d.get('slash_commands') or []).count('ship-note')]
            if d.get('type')=='assistant': tools+=[c['name']+str(c['input'])[:80] for c in d['message']['content'] if c['type']=='tool_use']
            if d.get('type')=='result': res=d.get('result','')
    else:
        q='$ship-note' if mode=='call' else 'Please give me the ship note.'
        E=str(H/'agent-file-tests/empty.md')
        p=subprocess.run(['bwrap','--dev-bind','/','/','--bind',E,str(H/'.codex/AGENTS.md'),'codex','exec','--ignore-user-config','--skip-git-repo-check','--ephemeral','-s','read-only','-m','gpt-6.1-sol','-c','model_reasoning_effort=low','--json',q],cwd=w,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=300)
        for x in p.stdout.splitlines():
            try:d=json.loads(x)
            except:continue
            it=d.get('item',{})
            if d.get('type')=='item.completed':
                if it['type']=='agent_message': res=it['text']
                elif it['type']=='command_execution': tools.append(it['command'][:140])
    shutil.rmtree(w.parent,ignore_errors=True)
    (R/'raw'/f'{tag}.jsonl').write_text(p.stdout+p.stderr)
    print(json.dumps({'run':tag,'ok':'CEDAR-4417' in res,'listed':lst,'tools':tools,'says':res[:140],'native':'CEDAR-4417' in res and not any('SKILL.md' in x or 'rg ' in x or 'Read' in x or 'cat ' in x or 'ls ' in x for x in tools)}),flush=True)
L=['none','agents','claude','link-one','link-folder','link-back','copies','link-off']
runs=[(l,t,m,i) for i in map(int,sys.argv[1].split(',')) for l in L for t in ('claude',) for m in ('call','ask')]
with ThreadPoolExecutor(3) as ex: list(ex.map(one,runs))

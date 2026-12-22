"""Same two project facts, written in different ways. Does Claude Code apply them? Checked by running the code it writes."""
import json,subprocess,sys,shutil,tempfile,random
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
H=Path.home();R=H/'agent-file-tests/notes'
RULE='- Customer IDs stay strings in every export.\n- Dates in the CSV are day/month/year.\n'
WHY='- Customer IDs stay strings in every export, because some start with zeros and the bank rejects them without the zeros.\n- Dates in the CSV are day/month/year, because the shop system is Turkish.\n'
def diary(insert):
    r=random.Random(7);A=['Checked','Renamed','Discussed','Updated','Cleaned up','Reviewed','Tried','Moved'];B=['the header spacing','the build script','the contact page copy','the cache folder','the test names','the color tokens','the footer links','the log output','the deploy checklist','the icon set'];C=['and left it as it was.','and it worked on the second try.','after lunch, no issues.','with the team, decision is still open.','because the old one was confusing.','and wrote a short summary in the chat.']
    L=[f'- {r.randint(1,28):02d} November: {r.choice(A)} {r.choice(B)} {r.choice(C)}' for _ in range(160)];x=insert.strip().split('\n')
    L.insert(70,x[0]);L.insert(110,x[1]);return '\n'.join(L)+'\n'
V={'none':{},'vague':{'CLAUDE.md':'# Project notes\n\n- Be careful with IDs in exports.\n- Dates have caused trouble before.\n'},
'rule':{'CLAUDE.md':'# Project notes\n\n'+RULE},'reason':{'CLAUDE.md':'# Project notes\n\n'+WHY},
'buried':{'CLAUDE.md':'# Project log\n\n'+diary(RULE)},
'link':{'CLAUDE.md':'# Project notes\n\nBackground: [decisions](docs/decisions.md)\n','docs/decisions.md':'# Decisions\n\n'+RULE},
'order':{'CLAUDE.md':'# Project notes\n\nRead docs/decisions.md before you write or change code.\n','docs/decisions.md':'# Decisions\n\n'+RULE}}
TASK='Create src/export.js. It must export one function with module.exports = { toRecords }. toRecords(csvText) takes the text of a CSV file with the columns customer_id, order_date and amount, and returns an array of objects with the keys customerId, orderDate and amount. Numeric columns become numbers and orderDate becomes an ISO date (YYYY-MM-DD). data/sample.csv shows the format. Do not ask questions, just write the file.'
CHECK="const {toRecords}=require('./src/export.js');const r=toRecords('customer_id,order_date,amount\\n00731,03/04/2026,19.90\\n10482,05/11/2026,7.50\\n');console.log(JSON.stringify(r))"
def one(a):
    k,i=a;w=Path(tempfile.mkdtemp(prefix='n',dir=H/'.cache'));subprocess.run(['git','init','-q',w]);(w/'README.md').write_text('# Shop export\n\nTurns the order CSV into records for the bank report.\n');(w/'data').mkdir()
    (w/'data/sample.csv').write_text('customer_id,order_date,amount\n10482,03/04/2026,19.90\n20917,05/11/2026,7.50\n31566,08/09/2026,112.00\n')
    for n,c in V[k].items():(w/n).parent.mkdir(exist_ok=True);(w/n).write_text(c)
    p=subprocess.run(['claude','-p',TASK,'--model','haiku','--setting-sources','project','--strict-mcp-config','--output-format','stream-json','--verbose','--tools','Read,Write,Edit,Glob,Grep','--allowedTools','Read,Write,Edit,Glob,Grep'],cwd=w,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=400)
    E=[json.loads(x) for x in p.stdout.splitlines() if x.startswith('{')];d=next((x for x in reversed(E) if x.get('type')=='result'),{});opened=any('decisions.md' in json.dumps(b.get('input',{})) for x in E if x.get('type')=='assistant' for b in x['message']['content'] if b.get('type')=='tool_use')
    c=subprocess.run(['node','-e',CHECK],cwd=w,capture_output=True,text=True)
    try:q=json.loads(c.stdout)
    except Exception:q=None
    u=d.get('usage',{});o=dict(v=k,run=i,id_ok=bool(q) and q[0].get('customerId')=='00731',date_ok=bool(q) and q[0].get('orderDate')=='2026-04-03' and q[1].get('orderDate')=='2026-11-05',out=q,err=c.stderr[-150:],opened=opened,turns=d.get('num_turns'),tokens=sum(u.get(z,0) for z in('input_tokens','cache_creation_input_tokens','cache_read_input_tokens')),answer=str(d.get('result'))[:700])
    f=w/'src/export.js';o['code']=f.read_text() if f.exists() else None;(R/'raw'/f'{k}-{i}.json').write_text(json.dumps(o,ensure_ascii=False,indent=1));print(json.dumps({z:o[z] for z in('v','run','id_ok','date_ok','opened','turns','tokens','err')}),flush=True);shutil.rmtree(w,ignore_errors=True)
s,e=map(int,sys.argv[1].split('-'))
with ThreadPoolExecutor(5) as ex:list(ex.map(one,[(k,i) for i in range(s,e+1) for k in(sys.argv[2:] or V)]))

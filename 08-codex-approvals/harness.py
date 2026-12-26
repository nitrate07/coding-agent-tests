"""Real Codex app-server + fake local model: which commands make Codex ask? No model quota used."""
import json,os,subprocess,sys,threading,time,tempfile,shutil,queue
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
CODEX=[os.environ['CODEX_BIN']] if os.environ.get('CODEX_BIN') else ['node',os.path.expanduser('~/.npm-global/lib/node_modules/@openai/codex/bin/codex.js')]
ROOT=os.path.dirname(os.path.abspath(__file__))
def run(name,config,cmd=None,rules=None,project_rules=None,trust='trusted',escalate=False,patch=None,answer='decline',prefix=None,limit=25,keep=None):
    base=keep or tempfile.mkdtemp(prefix='t-',dir=ROOT); home=base+'/home'; ws=base+'/ws'
    os.makedirs(home+'/rules',exist_ok=True); os.makedirs(ws,exist_ok=True); os.makedirs(base+'/out',exist_ok=True)
    F=lambda x:x.replace('OUT',base+'/out').replace('WS',ws) if x else x
    config,cmd,rules,project_rules,patch=map(F,(config,cmd,rules,project_rules,patch))
    if not os.path.isdir(ws+'/.git'): subprocess.run(['git','init','-q',ws]); [subprocess.run(['git','-C',ws,'config',k,v]) for k,v in(('user.name','t'),('user.email','t@example.com'))]
    st={'n':0,'tools':None,'out':[]}
    class H(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def do_GET(self):
            self.send_response(200); self.end_headers(); self.wfile.write(b'pong')
        def do_POST(self):
            raw=self.rfile.read(int(self.headers.get('content-length',0)))
            try: body=json.loads(raw)
            except Exception: body={}
            st['tools']=[t.get('name') or t.get('type') for t in body.get('tools',[])]; st['schema']=body.get('tools')
            for i in body.get('input',[]):
                if i.get('type','').endswith('call_output'): st['out'].append(i.get('output'))
            st['n']+=1
            if st['n']==1:
                if patch: item={'type':'custom_tool_call','call_id':'c1','name':'apply_patch','input':patch}
                else:
                    a={'cmd':(cmd or 'true').replace('PORT',str(port)),'yield_time_ms':5000}
                    if escalate: a.update(sandbox_permissions='require_escalated',justification='test')
                    if prefix: a['prefix_rule']=prefix
                    item={'type':'function_call','call_id':'c1','name':'exec_command','arguments':json.dumps(a)}
            else: item={'type':'message','role':'assistant','content':[{'type':'output_text','text':'done'}]}
            self.send_response(200); self.send_header('content-type','text/event-stream'); self.end_headers()
            for e in ({'type':'response.created','response':{'id':'r'}},{'type':'response.output_item.done','output_index':0,'item':item},
                      {'type':'response.completed','response':{'id':'r','usage':{'input_tokens':1,'output_tokens':1,'total_tokens':2}}}):
                self.wfile.write(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n".encode())
    srv=ThreadingHTTPServer(('127.0.0.1',0),H); port=srv.server_port
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    top,_,tables=config.partition('\n[')
    open(home+'/config.toml','w').write(f'model="gpt-5.5"\nmodel_provider="fake"\n{top}\n'+(('['+tables) if tables else '')+
      f'\n[model_providers.fake]\nname="fake"\nbase_url="http://127.0.0.1:{port}/v1"\nwire_api="responses"\n[projects."{ws}"]\ntrust_level="{trust}"\n')
    if rules: open(home+'/rules/default.rules','w').write(rules)
    if project_rules: os.makedirs(ws+'/.codex/rules',exist_ok=True); open(ws+'/.codex/rules/p.rules','w').write(project_rules)
    p=subprocess.Popen(CODEX+['app-server'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(base+'/err.txt','w'),text=True,env={**os.environ,'CODEX_HOME':home},cwd=ws)
    q=queue.Queue(); threading.Thread(target=lambda:[q.put(l) for l in p.stdout],daemon=True).start()
    def send(o): p.stdin.write(json.dumps(o)+'\n'); p.stdin.flush()
    send({'id':1,'method':'initialize','params':{'clientInfo':{'name':'test','version':'1'},'capabilities':{'experimentalApi':True}}})
    asks=[];items=[];errs=[];end=time.time()+limit;done=False
    while time.time()<end and not done:
        try:m=json.loads(q.get(timeout=1))
        except queue.Empty:
            if p.poll() is not None: errs.append('codex exited: '+open(base+'/err.txt').read()[-300:]); break
            continue
        me=m.get('method','')
        if m.get('id')==1 and 'result' in m: send({'method':'initialized'}); send({'id':2,'method':'thread/start','params':{'cwd':ws}})
        elif m.get('id')==2 and 'result' in m: send({'id':3,'method':'turn/start','params':{'threadId':m['result']['thread']['id'],'input':[{'type':'text','text':'go'}]}}); eff={k:m['result'].get(k) for k in('approvalPolicy','sandbox')}
        elif 'error' in m and 'id' in m: errs.append(m['error']); done=True
        elif 'id' in m and me: asks.append((me,m['params'])); send({'id':m['id'],'result':{'decision':answer(m['params']) if callable(answer) else answer}})
        elif me=='item/completed' and m['params']['item']['type'] in('commandExecution','fileChange'): items.append(m['params']['item'])
        elif me=='error': errs.append(m['params'])
        elif me=='turn/completed': done=True
    try: p.stdin.close()
    except OSError: pass
    p.terminate(); p.wait(); srv.shutdown()
    r={'test':name,'asked':len(asks),'ask':[(a,{k:v for k,v in b.items() if k in('reason','command','proposedExecpolicyAmendment','availableDecisions')}) for a,b in asks],
       'status':[i.get('status') for i in items],'exit':[i.get('exitCode') for i in items],'out':(str(st['out'][-1])[-220:] if st['out'] else None),'tools':st['tools'],'errors':errs[:2],'finished':done}
    r['rules_after']=open(home+'/rules/default.rules').read() if os.path.exists(home+'/rules/default.rules') else None
    r['out_files']=sorted(os.listdir(base+'/out')); r['schema']=st.get('schema'); r['effective']=locals().get('eff')
    if not keep: shutil.rmtree(base)
    return r
if __name__=='__main__':
    r=run('ilk','approval_policy="on-request"\nsandbox_mode="workspace-write"','echo hi > a.txt && cat a.txt')
    s=r.pop('schema'); print(json.dumps(r,indent=1)[:3000]); print(json.dumps([t for t in s or [] if t.get('name') in('exec_command','shell_command','shell')])[:3500])

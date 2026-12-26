"""Real Claude Code + fake local model: which commands make it ask? No model quota used."""
import json,os,subprocess,sys,threading,time,tempfile,shutil,queue
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
CLAUDE=os.environ.get('CLAUDE_BIN') or shutil.which('claude')
ROOT=os.path.dirname(os.path.abspath(__file__))
def run(name,cmd=None,allow=(),deny=(),ask=(),mode=None,tool=None,inp=None,answer='deny',keep=None,trust=True,local=None,extra=None,limit=40,where='local',files=None):
    base=keep or tempfile.mkdtemp(prefix='t-',dir=ROOT); ws=base+'/ws'; cfg=base+'/cfg'
    for d in(ws+'/.claude',ws+'/dir',cfg,base+'/out'): os.makedirs(d,exist_ok=True)
    if not os.path.isdir(ws+'/.git'):
        subprocess.run(['git','init','-q',ws]); open(ws+'/a.txt','w').write('one\n'); open(ws+'/s.sh','w').write('echo hi\n'); open(ws+'/package.json','w').write('{"scripts":{"test":"echo ok","test:unit":"echo ok"}}')
    for n,t in (files or {}).items(): open(ws+'/'+n,'w').write(t)
    F=lambda x:x.replace('OUT',base+'/out').replace('WS',ws) if isinstance(x,str) else x
    cmd=F(cmd); inp={k:F(v) for k,v in (inp or {'command':cmd,'description':'test'}).items()}; tool=tool or 'Bash'
    f=ws+('/.claude/settings.local.json' if where=='local' else '/.claude/settings.json')
    if where=='user': f=cfg+'/settings.json'
    if not os.path.exists(f): json.dump({'permissions':{'allow':[F(x) for x in allow],'deny':list(deny),'ask':list(ask)},**(extra or {})},open(f,'w'))
    json.dump({'hasCompletedOnboarding':True,'projects':{ws:{'hasTrustDialogAccepted':trust}}},open(cfg+'/.claude.json','w'))
    st={'n':0,'out':[]}
    class H(BaseHTTPRequestHandler):
        def log_message(self,*a): pass
        def do_HEAD(self): self.send_response(200); self.end_headers()
        def do_GET(self): self.send_response(404); self.end_headers()
        def do_POST(self):
            b=json.loads(self.rfile.read(int(self.headers.get('content-length',0))) or b'{}')
            if 'count_tokens' in self.path: d=b'{"input_tokens":10}'; self.send_response(200); self.send_header('content-type','application/json'); self.end_headers(); self.wfile.write(d); return
            main=any(t.get('name')==tool for t in b.get('tools',[])); res=[c for m in b.get('messages',[]) if isinstance(m.get('content'),list) for c in m['content'] if c.get('type')=='tool_result']
            if res: st['out']=[c.get('content') for c in res]
            use=main and not res; st['n']+=1
            block={'type':'tool_use','id':'toolu_test1','name':tool,'input':{}} if use else {'type':'text','text':''}
            delta={'type':'input_json_delta','partial_json':json.dumps(inp)} if use else {'type':'text_delta','text':'done'}
            ev=[{'type':'message_start','message':{'id':'msg_1','type':'message','role':'assistant','model':b.get('model'),'content':[],'stop_reason':None,'stop_sequence':None,'usage':{'input_tokens':1,'output_tokens':1}}},
                {'type':'content_block_start','index':0,'content_block':block},{'type':'content_block_delta','index':0,'delta':delta},{'type':'content_block_stop','index':0},
                {'type':'message_delta','delta':{'stop_reason':'tool_use' if use else 'end_turn','stop_sequence':None},'usage':{'output_tokens':1}},{'type':'message_stop'}]
            if not b.get('stream'):
                self.send_response(200); self.send_header('content-type','application/json'); self.end_headers(); self.wfile.write(json.dumps({'id':'msg_1','type':'message','role':'assistant','model':b.get('model'),'content':[{'type':'text','text':'done'}],'stop_reason':'end_turn','usage':{'input_tokens':1,'output_tokens':1}}).encode()); return
            self.send_response(200); self.send_header('content-type','text/event-stream'); self.end_headers()
            for e in ev: self.wfile.write(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n".encode())
    srv=ThreadingHTTPServer(('127.0.0.1',0),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
    env={k:v for k,v in os.environ.items() if not k.startswith(('CLAUDE','ANTHROPIC'))}
    env.update(CLAUDE_CONFIG_DIR=cfg,ANTHROPIC_BASE_URL=f'http://127.0.0.1:{srv.server_port}',ANTHROPIC_API_KEY='test-not-a-key',CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1',DISABLE_AUTOUPDATER='1')
    a=[CLAUDE,'-p','--input-format','stream-json','--output-format','stream-json','--verbose','--permission-prompt-tool','stdio','--strict-mcp-config']+(['--permission-mode',mode] if mode else [])
    p=subprocess.Popen(a,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=open(base+'/err.txt','w'),text=True,env=env,cwd=ws)
    q=queue.Queue(); threading.Thread(target=lambda:[q.put(l) for l in p.stdout],daemon=True).start()
    def send(o): p.stdin.write(json.dumps(o)+'\n'); p.stdin.flush()
    send({'type':'control_request','request_id':'i','request':{'subtype':'initialize'}}); send({'type':'user','message':{'role':'user','content':'go'}})
    asks=[];done=False;ver=None;end=time.time()+limit
    while time.time()<end and not done:
        try:m=json.loads(q.get(timeout=1))
        except queue.Empty:
            if p.poll() is not None: break
            continue
        if m.get('type')=='control_request' and m['request'].get('subtype')=='can_use_tool':
            r=m['request']; asks.append(r); up=r.get('permission_suggestions') or []
            d={'behavior':'allow','updatedInput':r['input']} if answer!='deny' else {'behavior':'deny','message':'no'}
            if answer=='always': d['updatedPermissions']=up
            send({'type':'control_response','response':{'subtype':'success','request_id':m['request_id'],'response':d}})
        elif m.get('type')=='system' and m.get('subtype')=='init': ver=m.get('claude_code_version')
        elif m.get('type')=='result': done=True
    try: p.stdin.close()
    except OSError: pass
    try: p.wait(5)
    except subprocess.TimeoutExpired: p.terminate(); p.wait()
    srv.shutdown(); txt=json.dumps(st['out'])
    sf=ws+'/.claude/settings.local.json'
    r={'version':ver,'test':name,'command':cmd or json.dumps(inp),'asked':len(asks),'reason':[x.get('decision_reason') for x in asks],'offered':[x.get('permission_suggestions') for x in asks],'result':txt[-260:],
       'saved':json.load(open(sf)).get('permissions',{}).get('allow') if os.path.exists(sf) else None,'finished':done,'err':open(base+'/err.txt').read()[-300:]}
    if not keep: shutil.rmtree(base)
    return json.loads(json.dumps(r).replace(base,'<test>'))
if __name__=='__main__':
    for t in(run('no rule','npm test'),run('rule','npm test',allow=['Bash(npm test)'])): print(json.dumps(t,indent=1))

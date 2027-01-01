"""What survives when the SSH connection drops? Real Codex, real OpenSSH server on 127.0.0.1, fake local model."""
import sys,glob; sys.path.insert(0,'.')
from ortak import *
K=ROOT+'/sshd'; PORT=22622
def sshd():
    for n in('host','user'):
        if not os.path.exists(f'{K}/{n}'): subprocess.run(['ssh-keygen','-q','-t','ed25519','-N','','-f',f'{K}/{n}'])
    shutil.copy(K+'/user.pub',K+'/auth'); L=K+'/kok/usr/lib/openssh'
    open(K+'/conf','w').write(f'Port {PORT}\nListenAddress 127.0.0.1\nHostKey {K}/host\nAuthorizedKeysFile {K}/auth\nPidFile {K}/pid\nUsePAM no\nStrictModes no\nPasswordAuthentication no\nSshdSessionPath {L}/sshd-session\nSshdAuthPath {L}/sshd-auth\nAcceptEnv X_*\n')
    os.environ['LD_LIBRARY_PATH']='TEST_FOLDER/sshd/kok/usr/lib/x86_64-linux-gnu'; return subprocess.Popen([K+'/kok/usr/sbin/sshd','-D','-e','-f',K+'/conf'],stderr=open(K+'/log','w'))
def ssh(cmd,tty):
    a=['ssh','-p',str(PORT),'-i',K+'/user','-o','StrictHostKeyChecking=no','-o','UserKnownHostsFile=/dev/null','-o','IdentitiesOnly=yes','-o','LogLevel=ERROR']+(['-tt'] if tty else ['-T'])+['127.0.0.1',cmd]
    return subprocess.Popen(a,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
def run(v,how):
    m=Model([X('sleep 7; echo ok > half.txt'),X('echo ok > end.txt')]); b,h,w=new(m); r={'codex':v,'how':how}; c=' '.join(BINS[v]); u='t'+os.path.basename(b)[2:].replace('_','')
    E=f'cd {w}; export CODEX_HOME={h} XDG_RUNTIME_DIR=/run/user/$(id -u); unset TMUX; '
    cmd={'foreground, terminal':E+c+' exec go','foreground, no terminal':E+c+' exec go < /dev/null','nohup':E+f'nohup {c} exec go > {b}/log 2>&1 < /dev/null & sleep 60',
         'tmux':E+f'tmux -L {u} new -s {u} "{c} exec go; sleep 60"','tmux, interactive':E+f'tmux -L {u} new -s {u} "{c}"',
         'interactive, no tmux':E+c,'systemd-run':E+f'systemd-run --user --unit={u} --same-dir --setenv=CODEX_HOME={h} --setenv=PATH="$PATH" {c} exec go; sleep 60'}[how]
    try:
        p=ssh(cmd,how!='foreground, no terminal')
        if 'interactive' in how:
            buf=[b'']; threading.Thread(target=lambda:[buf.__setitem__(0,buf[0]+x) for x in iter(lambda:p.stdout.read1(65536),b'')],daemon=True).start()
            time.sleep(6)
            p.stdin.write(b'go now'); p.stdin.flush(); time.sleep(1); p.stdin.write(b'\r'); p.stdin.flush()
        end=time.time()+20
        while time.time()<end and not any('sleep 7' in x for x in cmds(b)): time.sleep(.2)
        r['started']=any('sleep 7' in x for x in cmds(b)); time.sleep(1)
        p.kill(); p.wait(); time.sleep(2); r['codex_alive_2s_after']=any(' exec go' in x or x.endswith('codex') or 'codex.js' in x for x in cmds(b)); r['left_running']=sorted({x.replace(b,'')[-60:] for x in cmds(b)})[:6]; time.sleep(13)
        r['half']=os.path.exists(w+'/half.txt'); r['finished']=os.path.exists(w+'/end.txt')
        if how.startswith('tmux'): r['tmux_still_there']=subprocess.run(['tmux','-L',u,'ls'],capture_output=True).returncode==0; r['screen']=subprocess.run(['tmux','-L',u,'capture-pane','-p','-t',u],capture_output=True,text=True).stdout.strip()[-300:]
        if how.startswith('tmux'):
            q=ssh(f'tmux -L {u} attach -t {u}',True); z=[b'']; threading.Thread(target=lambda:[z.__setitem__(0,z[0]+x) for x in iter(lambda:q.stdout.read1(65536),b'')],daemon=True).start(); time.sleep(3); r['new_ssh_attach_shows_result']=b'done' in z[0]; q.kill()
        if how=='systemd-run': r['journal_shows_result']='done' in subprocess.run(['journalctl','--user','-u',u,'-o','cat','--no-pager'],capture_output=True,text=True).stdout
        if how=='interactive, no tmux':
            t=Term(BINS[v]+['resume','--last'],w,env(h)); r['back_shows_first_prompt']=t.until(lambda:b'go now' in t.buf and b'done' in t.buf,15); time.sleep(2); k=len(t.buf); m.steps=[X('echo ok > after.txt')]
            t.key('and now'); time.sleep(1); t.key('\r'); r['back_can_continue']=t.until(lambda:os.path.exists(w+'/after.txt'),15); r['model_still_has_first_prompt']='go now' in json.dumps(m.last_input); t.close()
        if 'foreground' in how:
            m.steps=[]; q=subprocess.run(BINS[v]+['exec','resume','--last','continue'],cwd=w,env=env(h),stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=40); t=json.dumps(m.last_input)
            r['resume_exit']=q.returncode; r['resume_knows_first_prompt']='"go' in t; r['resume_knows_command']='sleep 7' in t; r['resume_err']=q.stderr[-200:] if q.returncode else ''
    except Exception as e: r['error']=repr(e)[:300]
    subprocess.run(['tmux','-L',u,'kill-server'],capture_output=True); subprocess.run(['systemctl','--user','stop',u],capture_output=True); clean(b,m); return r
def cmds(b):
    o=[]
    for p in filter(str.isdigit,os.listdir('/proc')):
        try:
            if f'CODEX_HOME={b}' in open(f'/proc/{p}/environ','rb').read().decode(errors='ignore') or b in os.readlink(f'/proc/{p}/cwd'): o.append(open(f'/proc/{p}/cmdline','rb').read().replace(b'\0',b' ').decode(errors='ignore').strip())
        except OSError: pass
    return o
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    s=sshd(); time.sleep(1)
    H=['foreground, terminal','foreground, no terminal','nohup','tmux','tmux, interactive','interactive, no tmux','systemd-run']
    try:
        with ThreadPoolExecutor(4) as e,open(sys.argv[1],'w') as f:
            for r in e.map(lambda j:run(*j),[(v,x) for _ in range(int(sys.argv[2])) for v in BINS for x in H]): f.write(json.dumps(r)+'\n'); f.flush(); print({a:b for a,b in r.items() if a!='screen'})
    finally: s.terminate()

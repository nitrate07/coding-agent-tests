"""Stop only processes whose program or CODEX_HOME lies in this test's own temporary folders."""
import os,signal,sys
def stop(prefix):
    n=0
    for p in filter(str.isdigit,os.listdir('/proc')):
        if int(p)==os.getpid(): continue
        try:
            exe=os.readlink(f'/proc/{p}/exe'); env=open(f'/proc/{p}/environ','rb').read().decode(errors='ignore')
        except OSError: continue
        if exe.startswith(prefix) or f'\0CODEX_HOME={prefix}' in '\0'+env:
            try: os.kill(int(p),signal.SIGTERM); n+=1
            except OSError: pass
    return n
if __name__=='__main__': print('kapatilan',stop(os.path.dirname(os.path.abspath(__file__))+'/e-'))

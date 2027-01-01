"""Does an Interrupt hook run on Esc, and on a model error?"""
import olc; from olc import *
olc.HOOKS=''.join(f'[[hooks.{e}]]\n[[hooks.{e}.hooks]]\ntype="command"\ncommand="sh BASE/h.sh"\ntimeout=30\n' for e in('Stop','PermissionRequest','Interrupt'))
with ThreadPoolExecutor(4) as ex,open('esc.jsonl','w') as f:
    for r in ex.map(lambda j:run(*j),[(v,'tui',c) for _ in range(3) for v in BINS for c in('interrupt','fail')]): f.write(json.dumps(r)+'\n'); print(r['codex'],r['case'],r.get('end'),r.get('says_interrupted'),r.get('error'))

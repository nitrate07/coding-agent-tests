"""Is it nohup or the npm start script? Same test with the 0.173.0 program started directly."""
import olc; from olc import *
olc.BINS['0.173.0 native']=['~/.npm-global/lib/node_modules/@openai/codex/node_modules/@openai/codex-linux-x64/vendor/x86_64-unknown-linux-musl/bin/codex']
s=sshd(); time.sleep(1)
try:
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as e,open('nohup173.jsonl','w') as f:
        for r in e.map(lambda v:run(v,'nohup'),['0.173.0 native']*3+['0.173.0']*3): f.write(json.dumps(r)+'\n'); print(r)
finally: s.terminate()

# Raw results: Codex on a server

One JSON object per run. Real Codex 0.173.0 (npm) and 0.180.0 (program file), model replaced by `ortak.py`. 1 January 2027, Linux in WSL2. All keys are made up.

- `disconnect.jsonl` (42, `olc.py`): OpenSSH server on 127.0.0.1, ssh client killed during the first of two commands. `half` = first command finished, `finished` = whole task finished.
- `nohup173.jsonl` (6, `nohup173.py`): nohup with the 0.173.0 npm start script and with the program file inside it.
- `secrets1-3.jsonl` (18 each, `gizli.py`): environment variables, files, network, writing outside the project.
- `gizli2.jsonl` (24, `gizli2.py`): other processes' environment through /proc; permission profile.
- `ayar.jsonl` (6, `ayar.py`): the complete settings from the article.
- `guven.jsonl` (6) and `guven-tmp.jsonl` (6, both `guven.py`): the same settings in a project that is not trusted. In the second file all folders were under `/tmp`, which the sandbox leaves writable, so `wrote_outside` is true there.
- `komut.jsonl` (6, `komut.py`): the `systemd-run` and `codex sandbox` commands from the article.
- `pilot.jsonl` (14): first try, not counted. Contains the "already has an active writer" message.
- `system.txt`: logout settings of the test system.
- `codex exec` in an untrusted project is read-only: `../13-codex-sessions/izin.jsonl`.

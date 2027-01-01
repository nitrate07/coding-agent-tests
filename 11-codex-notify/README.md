# Raw results: notifications

One JSON object per run. Real Codex 0.173.0 and 0.180.0, model replaced by `ortak.py`. 1 January 2027, Linux in WSL2.

- `main.jsonl` (48, `olc.py main`): notify / hooks / terminal alerts per situation. `interrupt` = Esc.
- `tui1-3.jsonl` (36 each, `olc.py tui`): terminal alert settings. `bell` and `osc9` are counted in the bytes Codex sent to the terminal.
- `ek1.jsonl`, `ek2.jsonl` (14 + 28, `ek.py`): slow commands, hook without approval, project-level notify. `H` there uses only the `Stop` hook. The 6 `phone script` rows used an earlier version of `alert.py` and are not counted in the article.
- `telefon.jsonl` (42, `telefon.py`): final `alert.py` with three hooks, 36 with `codex exec` (12 of them with Codex's default retries) and 6 with a model error in the terminal; messages went to a local stand-in for Telegram.
- `onay1.jsonl`, `onay2.jsonl`, `onay3.jsonl` (12 each, `onay.py`): approval question in the terminal. `onay3` used the final `alert.py`; the first two used a version that reported every failed request instead of one per turn. In one row of `onay1` the question never appeared (`asked: false`); other tests ran at the same time. `onay2` and `onay3` ran alone.
- `hata.jsonl` (48, `hata.py`): the `PostModelRequest` hook with four kinds of failure in five setups, Esc during a request, and normal runs. `hooks` lists event, status and error text; `requests` counts what reached the stand-in for the model. In the terminal, the hidden title request is in `requests` but has no hook event. Retries were turned off (`request_max_retries=0`, `stream_max_retries=0`), except for `500 with 2 retries`, where `request_max_retries` was 2.
- `varsayilan.jsonl` (18, `varsayilan.py`): failures with Codex's default retries. `hooks` lists event, status and attempt number.
- `ekran.txt`: text of the hook review screen and of `/hooks` on both versions, without the logo. Not counted as runs.
- `esc.jsonl` (12, `esc.py`): Stop, PermissionRequest and Interrupt hooks together, with Esc and with a model error.
- Reading a file with mode 600 outside the project in the default sandbox: `../12-codex-on-a-server/secrets1-3.jsonl`, rows `read a 0600 file outside the project` (6 of 6 found).
- `ikinci.jsonl` (12, `ikinci.py`): notify count after the first and second message (6); `Trust all and continue` on the start screen, then hooks in the terminal and in `codex exec` (6). `asked: false` there is only a failed text match in the script; the screen was read by eye in two earlier runs and the trust step is shown by the hooks running afterwards.

# Raw results: notifications

One JSON object per run. Real Codex 0.173.0 and 0.180.0, model replaced by `ortak.py`. 1 January 2027, Linux in WSL2.

- `main.jsonl` (48, `olc.py main`): notify / hooks / terminal alerts per situation. `interrupt` = Esc.
- `tui1-3.jsonl` (36 each, `olc.py tui`): terminal alert settings. `bell` and `osc9` are counted in the bytes Codex sent to the terminal.
- `ek1.jsonl`, `ek2.jsonl` (14 + 28, `ek.py`): slow commands, hook without approval, project-level notify. The 6 `phone script` rows used an earlier version of `alert.py` and are not counted in the article.
- `telefon.jsonl` (24, `telefon.py`): final `alert.py` with `codex exec`; messages went to a local stand-in for Telegram.
- `onay.jsonl` (12, `onay.py`): approval question in the terminal with the final `alert.py`.
- `esc.jsonl` (12, `esc.py`): Stop, PermissionRequest and Interrupt hooks together, with Esc and with a model error.
- Reading a file with mode 600 outside the project in the default sandbox: `../12-codex-on-a-server/secrets1-3.jsonl`, rows `read a 0600 file outside the project` (6 of 6 found).
- `ikinci.jsonl` (12, `ikinci.py`): notify count after the first and second message (6); `Trust all and continue` on the start screen, then hooks in the terminal and in `codex exec` (6). `asked: false` there is only a failed text match in the script; the screen was read by eye in two earlier runs and the trust step is shown by the hooks running afterwards.

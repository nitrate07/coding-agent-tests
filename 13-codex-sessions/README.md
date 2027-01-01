# Raw results: several Codex sessions

One JSON object per run. Real Codex 0.173.0 and 0.180.0, model replaced by `ortak.py`. 1 January 2027, Linux in WSL2.

- `ayni.jsonl` (60, `ayni.py`): two sessions at the same time in one folder. A changes line 2 first; B acts afterwards. 7 cases with `workspace-write`, 3 with `danger-full-access`.
- `wt.jsonl` (12, `wt.py`): `--worktree`, and two folders made with `git worktree add`, including the merge.
- `devam.jsonl` (24, `devam.py`): resume, `--all`, session ID, merging a `--worktree` session back, `.worktreeinclude`, `codex --worktree` in the terminal window.
- `kimlik.jsonl` (6, `kimlik.py`): two `--worktree` sessions, resumed from the main folder with `--last --all` and by session ID.
- `izin.jsonl` (36, `izin.py`): no `sandbox_mode` in the settings; trusted and untrusted project, with and without `--worktree` and `--sandbox`.

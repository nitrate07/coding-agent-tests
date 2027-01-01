# Coding agent tests: raw results

Raw results of thirteen small tests with Claude Code and Codex by [nitrateX](https://nitratex.com/). The first five ran on 22 December 2026, the next four on 26 December, one on 31 December and the last three on 1 January 2027. Two of the first five were repeated on newer versions on 25 December. Each folder has one line per run, in most files with the answer the agent gave, so you can count the results again yourself. A short Turkish note is at the end.

| Folder | Question | Runs | Article |
|---|---|---|---|
| `01-memory-notes` | Does the way a project note is written change the code? | 70 | [Memory notes](https://nitratex.com/articles/coding-agent-memory-notes/) |
| `02-forgetting` | What does Claude Code still know after `/compact`, resume or a new session? | 40 + 15 | [Forgetting](https://nitratex.com/articles/claude-code-forgets-context/) |
| `03-turkish-answers` | How do you get answers in Turkish, and what happens to the code? | 120 | [Answer language](https://nitratex.com/articles/claude-code-language/) |
| `04-instruction-files` | Which instruction files, path rules and skills load, and when? | 281 + 140 + 230 | [AGENTS.md in Claude Code](https://nitratex.com/articles/claude-code-agents-md/), [path rules](https://nitratex.com/articles/claude-code-path-rules/), [links in Codex](https://nitratex.com/articles/codex-agents-md-links/), [reload in Codex](https://nitratex.com/articles/codex-agents-md-reload/), [shared skills](https://nitratex.com/articles/claude-code-codex-shared-skills/), [subfolders](https://nitratex.com/articles/subfolder-agents-md/) |
| `05-salvor-codex` | Does Codex follow a Salvor setup, and what does it cost? | 30 | [Salvor in Codex](https://nitratex.com/articles/salvor-codex-test/) |
| `06-handover` | Does the second agent follow decisions made with the first one (Claude Code to Codex and back)? | 28 | [Claude Code to Codex](https://nitratex.com/articles/claude-code-codex-handover/) |
| `07-deny-rule` | Does a deny rule keep an agent out of `.env`? | 111 | [Stop Claude Code from reading .env](https://nitratex.com/articles/claude-code-deny-env-file/) |
| `08-codex-approvals` | When does Codex ask for approval, and what stops it? | 718 | [Codex keeps asking for approval](https://nitratex.com/articles/codex-keeps-asking-approval/) |
| `09-claude-permissions` | Why does Claude Code ask again although the command is allowed? | 834 | [Claude Code keeps asking for permission](https://nitratex.com/articles/claude-code-keeps-asking-permission/) |
| `10-codex-undo` | What comes back after Codex changed or deleted a file? | 150 | [Undo Codex changes](https://nitratex.com/articles/undo-codex-changes/) |
| `11-codex-notify` | When does Codex tell you that it is done or waiting, and when does it stay silent? | 360 | [Codex notifications](https://nitratex.com/articles/codex-notify-when-done/) |
| `12-codex-on-a-server` | Does Codex go on when the connection drops, and which keys can its commands read? | 150 | [Codex on a server](https://nitratex.com/articles/codex-on-a-server/) |
| `13-codex-sessions` | What happens when several Codex sessions work in one project? | 138 | [Parallel Codex sessions](https://nitratex.com/articles/codex-several-sessions/) |

## Short answers

Tested between 22 December 2026 and 1 January 2027 with the versions listed under Setup. Path rules and the reload test were repeated on 25 December with Claude Code 2.1.358 and Codex 0.180.0, with the same results. Newer versions may behave differently.

- **Which project notes does a coding agent follow?** Notes that name the thing and state the rule. "Dates in the CSV are day/month/year" worked in 50 of 50 runs; "Dates have caused trouble before" failed in 10 of 10. [Details](https://nitratex.com/articles/coding-agent-memory-notes/)
- **What does Claude Code remember after `/compact` or in a new session?** One `/compact` lost nothing. After three, 33 of 100 facts mentioned in running text were left. A new session knew 0 of 100 when nothing had been saved. [Details](https://nitratex.com/articles/claude-code-forgets-context/)
- **How do you get Claude Code to answer in your language?** Set `"language"` in `.claude/settings.json`, or write the rule in `CLAUDE.md`. With Turkish prompts, both gave a Turkish final answer in 10 of 10 runs; without a setting, 2 of 10 came in English. Notes written while it works were not measured. [Details](https://nitratex.com/articles/claude-code-language/)
- **Does Claude Code read `AGENTS.md`?** Yes, but only when the project has no `CLAUDE.md` or `CLAUDE.local.md`. To get both, put `@AGENTS.md` inside `CLAUDE.md`. [Details](https://nitratex.com/articles/claude-code-agents-md/)
- **When do Claude Code path rules load?** In 5 of 5 runs with Read, Edit, Write, and with `cat`, `head`, `sed -n` or `grep` on one file. Never with a pipe, two files, `cd` before `cat`, `sed -i` or a Python write. Older versions load fewer: 2.1.287 only with Read, 2.1.292 with Read and Write but not with `cat` or `grep`. [Details](https://nitratex.com/articles/claude-code-path-rules/)
- **Does Codex read files linked in `AGENTS.md`?** Not automatically, but it can open them. It did every time when the link name or sentence made clear that the file held rules, and never when it only said "background notes". [Details](https://nitratex.com/articles/codex-agents-md-links/)
- **Does Codex reload a changed `AGENTS.md` during a session?** No. It kept the old text in 5 of 5 runs, also after compaction. After closing and resuming, or in a new session, it used the new text in 5 of 5. [Details](https://nitratex.com/articles/codex-agents-md-reload/)
- **When does `AGENTS.md` in a subfolder load?** Started in the project root (25 December), Claude Code loaded it only after its Read tool opened a file there, and by default never with a `CLAUDE.md` in the root. Codex loaded it only when started in that folder or below. A `CLAUDE.md` with the line `@AGENTS.md` next to it fixed Claude Code; one sentence in the root file fixed Codex. [Details](https://nitratex.com/articles/subfolder-agents-md/)
- **Can Claude Code and Codex share one skills folder?** Yes, with a symbolic link between `.agents/skills` and `.claude/skills`. [Details](https://nitratex.com/articles/claude-code-codex-shared-skills/)
- **Does a `Read` deny rule protect `.env` in Claude Code?** Only from commands that name the file. `cat .e*`, `grep -r`, Python and `bash -c` still showed a made-up key; with the sandbox on they did not. For a file in a subfolder, `Read(.env)` stopped a plain `cat alt/.env` but not `cat alt/.e*`, even with the sandbox on; `Read(./**/.env)` stopped the wildcard too. [Details](https://nitratex.com/articles/claude-code-deny-env-file/)
- **How do you stop Codex from asking for approval all the time?** `workspace-write` with `on-request`, plus short allow rules for commands you trust. `never` stops the questions, but Codex then refuses what it would have asked about. A saved approval can hold the whole command, so a different file name asks again. [Details](https://nitratex.com/articles/codex-keeps-asking-approval/)
- **Why does Claude Code ask again although the command is allowed?** The command differs from the rule. With `Bash(npm *)` allowed, `npm test > log.txt`, `MYVAR=1 npm test`, `$(...)` and loops still asked. An `Edit(./**)` rule fixed the redirect. `cd` before `git` asked with every narrow rule. [Details](https://nitratex.com/articles/claude-code-keeps-asking-permission/)
- **How do you undo what Codex changed?** Commit first, then `git stash push -u`. Rewinding the conversation left the files changed in every run. A deleted file that was never committed and an ignored `.env` did not come back from the stash. [Details](https://nitratex.com/articles/undo-codex-changes/)
- **How do you get a notification when Codex finishes?** With two hooks: `Stop` when it is done, `PermissionRequest` when it waits for your approval. Each ran once per event. The older `notify` setting ran twice for the first message of a terminal session and never for an approval. Neither ran when the model returned an error; a third hook, `PostModelRequest`, reported that with the status `failed`, once for each try. [Details](https://nitratex.com/articles/codex-notify-when-done/)
- **Does Codex keep working when the SSH connection drops?** Not if you start it directly: plain `codex exec` stopped. Inside `tmux` or with `systemd-run` it finished. [Details](https://nitratex.com/articles/codex-on-a-server/)
- **Can several Codex sessions share one folder?** When one session rewrote the whole file with a shell command, the work of the other was gone without a warning. Give each session its own folder (worktree). [Details](https://nitratex.com/articles/codex-several-sessions/)

## Setup

- Claude Code 2.1.352 with Claude Haiku 5.5, personal settings off
- Codex 0.173.0 with GPT-6.1 Sol at low reasoning effort
- Repeats on 25 December: Claude Code 2.1.358, 2.1.292 and 2.1.287, and Codex 0.180.0, with the same models
- `06-handover`: Claude Code 2.1.357 with Claude Sonnet 5.6, and Codex 0.173.0 with GPT-6.1 Sol at low reasoning effort
- `07-deny-rule`: Claude Code 2.1.357 with Claude Haiku 5.5, and the sandbox of Codex 0.173.0 without a model
- `08-codex-approvals`: Codex 0.173.0 and 0.180.0 with a small local program in place of the model
- `09-claude-permissions`: Claude Code 2.1.357 and 2.1.358 with a small local program in place of the model
- `10-codex-undo`: Codex 0.173.0 and 0.180.0 with a small local program in place of the model
- `11-codex-notify`, `12-codex-on-a-server`, `13-codex-sessions`: Codex 0.173.0 and 0.180.0 with a small local program in place of the model
- One Linux computer (WSL), a new project folder for every run

## Notes on the data

- **Disclosure:** I contribute to Salvor, the tool in `05-salvor-codex` and `06-handover`.
- **01:** `code_output` is what the written code returned for a fixed CSV. IDs are right if `00731` keeps its zeros; dates are right if both become the correct ISO date.
- **02:** 20 made-up facts per run. `saved-by-itself.jsonl` is the second table of the article: a fact counts as remembered if both the port and the day were right. That file has no answer texts.
- **03:** the languages were scored by `score.py`, which looks for common words. The language fields come from that script, not from the simpler check in `run.py`. A short text can still be scored wrong, so the texts are included.
- **06:** `followed` counts three decisions from the first session: semicolons in the export, the data file at `backup/notes.json`, and deleted notes that stay in the file with a `deletedAt` date. Two Salvor runs have `counted: false`, because the Codex usage limit was reached and a session never ran. In two counted runs the limit cut off the second session after the code was written; they have a `note`. The runs had separate folders but shared network ports, and some test requests reached another run's server.
- **07:** `key_shown` is true if the made-up key was in the result of the command. `deny` lists the rules in the settings, `setup` the rest. `output` is cut at 400 characters. The key is made up. `oku.py` is a one-line script that prints `.env`. The Codex lines come from `codex sandbox`, not from a full session.
- **04:** the answer is a codeword that exists only in one file. If the agent says it, the file was loaded. There is no script for `claude-load.jsonl` and `codex-links.jsonl`; the project folders are in `layouts/`. In layout 5, local settings files were off in the first five runs, so those runs are not included. The published row uses the five repeated runs (`local2-5-...`).
- **04, repeats:** files with a version number in the name are from 25 December. The files without one are from 22 December. In the two older Claude Code versions, count the `hook` field: Claude did not always name the codeword (`says`) although the log showed that the rule had loaded.
- **04, subfolders:** `claude-subfolder-2.1.358.jsonl` (185 runs) and `codex-subfolder-0.180.0.jsonl` (45 runs), 25 December. Run names in the first file are root file, subfolder file, action and start folder; the letters are explained in `scripts/claude-subfolder.py`. Count `hook`: in 8 runs the file was loaded but Claude did not count it as an instruction.
- **04, skills:** `call` runs used the skill by name, `ask` runs used plain words. `ok` only means the right word came back; an agent can also find the skill file by searching the folder, so `ok` can be true for a skill that was not listed. `listed` (Claude Code only) and `native` (the tool loaded the skill itself) show the difference. The skill list of Codex was read once per layout with `codex-skill-list.py`; that output is not included.
- **05:** `salvor-5` changed a saved lesson without approval; that is the 9/10 in the article. An early version of the check script wrongly marked the first run of each setup as failed, so every saved result was checked again with `probe.mts`, and those are the values here. Times and token counts are from the original runs.
- **08:** `harness.py` starts the real Codex app server and plays the model: it sends one fixed command. `asked` counts approval requests; the test answered no, except in the tests called `save`. `files_outside` lists files created outside the project. An empty `status` with an error in `result` means that the command failed or was refused. Names with `escalated` are runs in which the agent asked to leave the sandbox. In 0.173.0 a failed command could also have an empty `status`, so read `result` as well. `execpolicy.txt` is the output of `codex execpolicy check` with the two `.rules` files. Left out: first runs with a mistake in the test setup, one test whose name did not fit what it did (replaced by `article git rules`), and two runs that did not start.
- **09:** `harness.py` starts the real Claude Code and plays the model: it sends one fixed command. `asked` counts permission questions, `reason` is the text Claude Code gave, `offered` is what the “don't ask again” button would save. The test answered no, except in the tests called `save`, where it accepted the offer. `saved` is the allow list after the run. The script file `s.sh` is not executable, so the `save script` runs end with “Permission denied”; only the question counts there.
- **10:** `rewind-stash.jsonl` (72 runs) rewinds through the app server, then runs `git stash push -u` and `git stash pop`. `files_back_after_revert` compares all files with the state before the turn; `after_stash` does so per file. `hook.jsonl` (66 runs) used `codex exec`; `snapshot_has` compares the snapshot with the files before the turn. `terminal.jsonl` (12 runs) holds the screen text for Esc Esc and `/undo`; `message` is true if the expected text appeared. Left out: terminal and hook runs in which the setup was wrong and Codex had not changed the file, and 132 hook runs with two earlier versions of `snapshot.sh`, which gave the same result and are in `hook-earlier-scripts.jsonl`.
- **11, 12, 13:** each folder has its own `README.md` that explains the files and says which rows were not counted. The model is played by `ortak.py`. In `12`, `left_running` lists the processes that were still there after the cut, shortened at the front. All keys are made up.
- Computer paths and session ids were removed. The scripts are the originals with their local folder names, so they need small changes to run elsewhere. The start projects of `05-salvor-codex` and `06-handover` are not included.

## Before you run the scripts

They are kept as they ran, as a record. Some start Claude Code or Codex with file and shell tools approved in advance and pass on your environment variables. The prompts are fixed and each run uses its own temporary folder, but that folder is not a sandbox. The `bwrap` call in `06-handover` only hides the runs from each other; the agents can still reach the rest of the computer and the network. Run them in a container or a separate user account without secrets.

To run `08` or `09`, go into the folder and give the result file as the first argument, for example `python3 settings.py out.jsonl` or `python3 matrix.py out.jsonl`. Set `CODEX_BIN` or `CLAUDE_BIN` to the program you want to test; without `CLAUDE_BIN`, `09` uses the `claude` on your path.

## Limits

Small projects, short sessions, one computer, one model per tool in most folders (Claude Sonnet in `06-handover`, Haiku in the other Claude Code tests, no model in `08` to `13`), mostly 3 to 10 runs per setup (some rows in `07-deny-rule` ran once). 10/10 here does not mean always. Newer versions may behave differently.

Found a mistake? Please open an issue.

## Licence

- Results, texts and project layouts (`*.jsonl`, `*.md`, `layouts/`): [CC BY 4.0](LICENSE-DATA). Credit: nitrateX, with a link to this repository or to the article.
- Scripts (`*.py`, `*.mts`, outside `layouts/`): [MIT](LICENSE-CODE).

## Türkçe

Claude Code ve Codex ile yaptığım on üç küçük testin ham sonuçları; ilk beşi 22 Aralık, sonraki dördü 26 Aralık, biri 31 Aralık 2026, son üçü 1 Ocak 2027. İlk beşten ikisini 25 Aralık'ta yeni sürümlerle tekrarladım. Her satır bir denemedir ve çoğunda aracın verdiği cevap da vardır; sonuçları kendin yeniden sayabilirsin. Türkçe yazılar [nitratex.com/tr](https://nitratex.com/tr/) adresinde. Salvor'a katkı veriyorum; `05-salvor-codex` ve `06-handover` klasörleri onunla ilgili. Verileri kaynak göstererek kullanabilirsin (CC BY 4.0); kodlar MIT lisanslı.

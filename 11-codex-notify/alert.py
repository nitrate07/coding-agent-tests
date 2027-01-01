#!/usr/bin/env python3
# Sends one Telegram message. Text comes from the command line, or from the hook event.
import json, pathlib, sys, urllib.parse, urllib.request

if len(sys.argv) > 1:
    text = " ".join(sys.argv[1:])
else:
    event = json.load(sys.stdin)
    name = event["hook_event_name"]
    if name == "PostModelRequest":  # runs after every model request
        last = pathlib.Path.home() / ".codex/alert-last"
        if event["status"] != "failed" or (last.exists() and last.read_text() == event["turn_id"]):
            sys.exit()  # no error, or already reported in this turn
        last.write_text(event["turn_id"])
    text = {"PermissionRequest": "Codex is waiting for your OK",
            "PostModelRequest": "Codex got an error from the model"}.get(name, "Codex finished its turn")
    text += ": " + pathlib.Path(event["cwd"]).name

token, chat = (pathlib.Path.home() / ".codex/telegram").read_text().split()
data = urllib.parse.urlencode({"chat_id": chat, "text": text}).encode()
try:
    urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data, timeout=10)
except OSError as error:
    print(error, file=sys.stderr)

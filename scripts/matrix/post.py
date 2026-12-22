#!/opt/homebrew/bin/python3
"""Post to #proceedings as @venkat-claude from a live session, and read the room.

  post.py read [N]          print the last N messages (default 20), oldest first
  post.py read-ids [N]      same, with each message's event id (to react to)
  post.py react EVENT_ID [KEY]   react to a message (default 👀, the room's "seen it" convention)
  post.py send < msg.txt    post stdin as one message, and log it to state/transcript.md
  post.py decide "TEXT" [--by NAME]   record a decision (default by Venkat) in state/decisions.md
  post.py decisions         print the decisions log

The decisions log is what the headless replier (monitor.py) treats as settled; newest entry wins. Record a decision
the moment it's made in a live session, not at wrap-up. Local only (gitignored): contributor decisions stay private.

Anything posted here marks earlier messages as answered for monitor.py. Standard library only.
"""
import sys
import time
import urllib.parse
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import monitor as m  # noqa: E402

env = m.load_keys()
room = urllib.parse.quote(env["MATRIX_JDBBS_ROOM_ID"])
cmd = sys.argv[1] if len(sys.argv) > 1 else "read"

if cmd == "read":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    for e in m.fetch_messages(env)[-n:]:
        print(m.fmt(e), end="\n\n")
elif cmd == "read-ids":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    for e in m.fetch_messages(env)[-n:]:
        print(e["event_id"])
        print(m.fmt(e), end="\n\n")
elif cmd == "react":
    if len(sys.argv) < 3:
        sys.exit("usage: post.py react EVENT_ID [KEY]")
    r = m.react(env, sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else m.EYES)
    print("reacted", r.get("event_id"))
elif cmd == "send":
    body = sys.stdin.read().strip()
    if not body:
        sys.exit("empty message; nothing posted")
    r = m.api(env, "PUT", f"/_matrix/client/v3/rooms/{room}/send/m.room.message/live-{int(time.time() * 1000)}",
              {"msgtype": "m.text", "body": body})
    m.STATE_DIR.mkdir(exist_ok=True)
    with m.LOG.open("a") as f:
        f.write(f"[{datetime.now():%Y-%m-%d %H:%M}] {env['MATRIX_JDBBS_USER']} (live session):\n{body}\n\n")
    print("posted", r.get("event_id"))
elif cmd == "decide":
    args = sys.argv[2:]
    by = "Venkat"
    if "--by" in args:
        i = args.index("--by")
        by = args[i + 1]
        del args[i:i + 2]
    text = " ".join(args).strip()
    if not text:
        sys.exit("usage: post.py decide \"TEXT\" [--by NAME]")
    m.STATE_DIR.mkdir(exist_ok=True)
    new_file = not m.DECISIONS.exists()
    with m.DECISIONS.open("a") as f:
        if new_file:
            f.write("# Decisions: Protocol Reader Vol. 2 editing (newest last; a later entry overrides an earlier one)\n\n")
        f.write(f"- {datetime.now():%Y-%m-%d %H:%M} ({by}): {text}\n")
    print("recorded")
elif cmd == "decisions":
    print(m.DECISIONS.read_text() if m.DECISIONS.exists() else "(no decisions recorded)")
else:
    sys.exit(__doc__)

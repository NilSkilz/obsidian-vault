#!/usr/bin/env python3
"""Put a work question to Harbourmaster (Rob's Superdry work agent on his iMac).

Read-only on its side: it looks things up (Superdry GitHub, Jira, Confluence,
Slack history, its notes, the web) but never changes anything. Rob gets a
Telegram ping from Harbourmaster for every question asked.

Usage:
  ask-harbourmaster.py ping                 health check, no Claude spend
  ask-harbourmaster.py "question"           new conversation
  ask-harbourmaster.py -f "follow-up"       continue the last conversation
  ask-harbourmaster.py -s SESSION "q"       continue a specific conversation
  echo "long question" | ask-harbourmaster.py -
  ask-harbourmaster.py -g "explain X"       GENERIC knowledge offload (see below)

Generic mode (-g, agreed with Rob 2026-12-06): context-free "explain / research"
questions (e.g. R vs Python for stats, how a library works) go to Harbourmaster
to save personal-plan tokens. Guarded: a blocklist refuses anything personal
(family, kink, money, health, home infra, names, emails, IPs, paths) and a
daily cap stops it eating Harbourmaster's own allowance. Refused = answer it
myself, never reword it to sneak past.

Prints the answer on stdout; the session id goes to stderr (and is saved for -f).
Answers can take up to 10 minutes. The secret is never printed.
"""
import argparse, hashlib, hmac, json, os, secrets, sys, time, urllib.error, urllib.request

BASE = os.environ.get("HM_BASE", "http://192.168.1.41:4849")
SECRET_FILE = os.path.expanduser("~/.config/jarvis/harbourmaster-api.secret")
STATE = os.path.expanduser("~/.local/state/jarvis/harbourmaster-session")
MAX_Q = 8000
CAP_FILE = os.path.expanduser("~/.local/state/jarvis/harbourmaster-generic-count")
GENERIC_DAILY_CAP = 12

import re
PERSONAL = re.compile(r"""(?ix)
  \b(rob|aimee|dexter|logan|tash|sean|raven|luke|mary|stokes|jarvis|tide|tethered|haven|
  deviance|liaisons|cracky|kernow|crackington|saline|fuck-?io|scaffold\s*rig|boudoir|
  r2-?d2|artoo|wife|husband|son|sons|kids?|daughter|partner|girlfriend|boyfriend|
  enm|poly(amor\w*)?|kink\w*|bdsm|fet(life)?|shibari|rope|bondage|dom|sub|play\s*party|e-?stim|
  sex\w*|orgasm\w*|nude\w*|
  salary|payslip|mortgage|bank|starling|monzo|debt|deficit|contract\s*hunt|jobserve|cv|
  antidepressant\w*|cpap|apnoea|therapy|mood|depress\w*|anxiety|
  home\s*assistant|proxmox|unifi|octopus|mg4|plex|radarr|sonarr|
  my\s+(house|home|family|health|doctor|gp|car|money|address))\b
  | [\w.+-]+@[\w-]+\.[\w.]+          # email
  | \b\d{1,3}(\.\d{1,3}){3}\b        # IP
  | (/home/|/data/|~/)                  # local paths
  | \b[A-Z]{1,2}\d{1,2}[A-Z]?\s*\d[A-Z]{2}\b   # UK postcode
  | \b(\+44|07)\d{3}\s?\d{6}\b        # UK phone
""")


def generic_guard(q):
    hit = PERSONAL.search(q)
    if hit:
        sys.exit(f"harbourmaster: REFUSED generic offload, personal marker {hit.group(0)!r}. Answer it locally.")
    today = time.strftime("%Y-%m-%d")
    try:
        day, n = open(CAP_FILE).read().split()
        n = int(n) if day == today else 0
    except (FileNotFoundError, ValueError):
        n = 0
    if n >= GENERIC_DAILY_CAP:
        sys.exit(f"harbourmaster: generic daily cap ({GENERIC_DAILY_CAP}) reached. Answer it locally.")
    os.makedirs(os.path.dirname(CAP_FILE), exist_ok=True)
    with open(CAP_FILE, "w") as f:
        f.write(f"{today} {n + 1}")


def call(method, path, payload=None, timeout=700):
    with open(SECRET_FILE) as f:
        secret = f.read().strip().encode()
    body = b"" if payload is None else json.dumps(payload).encode()
    ts, nonce = str(int(time.time())), secrets.token_hex(16)
    msg = f"{ts}\n{nonce}\n{method}\n{path}\n{hashlib.sha256(body).hexdigest()}".encode()
    headers = {
        "Content-Type": "application/json",
        "X-HM-Timestamp": ts,
        "X-HM-Nonce": nonce,
        "X-HM-Signature": hmac.new(secret, msg, hashlib.sha256).hexdigest(),
    }
    req = urllib.request.Request(BASE + path, data=body if method == "POST" else None,
                                 method=method, headers=headers)
    # No proxies: Harbourmaster refuses proxied requests.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:500]
        sys.exit(f"harbourmaster: HTTP {e.code}: {detail}")
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        sys.exit(f"harbourmaster: unreachable ({e}). Is the iMac awake and Harbourmaster running?")


def main():
    p = argparse.ArgumentParser(description="Ask Harbourmaster a work question.")
    p.add_argument("question", help='question text, "-" for stdin, or "ping"')
    p.add_argument("-s", "--session", help="continue this session")
    p.add_argument("-f", "--follow", action="store_true", help="continue the last session")
    p.add_argument("-g", "--generic", action="store_true",
                   help="context-free explain/research offload (guarded + capped)")
    p.add_argument("--check", action="store_true", help="with -g: run the guard only, don't send")
    p.add_argument("--json", action="store_true", help="print the raw JSON response")
    a = p.parse_args()

    if a.question == "ping":
        print(json.dumps(call("GET", "/v1/ping", timeout=15)))
        return

    q = sys.stdin.read() if a.question == "-" else a.question
    q = q.strip()
    if not q:
        sys.exit("harbourmaster: empty question")
    if len(q) > MAX_Q:
        sys.exit(f"harbourmaster: question is {len(q)} chars, limit {MAX_Q}")

    if a.generic:
        if a.check:
            m = PERSONAL.search(q)
            print(f"REFUSED: {m.group(0)!r}" if m else "OK")
            return
        generic_guard(q)
        q = ("[Generic knowledge question, no work context needed. Answer from general "
             "knowledge/the web; don't search Superdry systems unless it's clearly relevant.]\n\n" + q)

    session = a.session
    if a.follow and not session:
        try:
            session = open(STATE).read().strip() or None
        except FileNotFoundError:
            sys.exit("harbourmaster: no previous session to follow up")

    out = call("POST", "/v1/ask", {"question": q, **({"session": session} if session else {})})
    if out.get("session"):
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        with open(STATE, "w") as f:
            f.write(out["session"])
    if a.json:
        print(json.dumps(out, indent=2))
    else:
        print(out.get("answer", ""))
        print(f"[session {out.get('session')} · {out.get('seconds')}s]", file=sys.stderr)


if __name__ == "__main__":
    main()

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

Prints the answer on stdout; the session id goes to stderr (and is saved for -f).
Answers can take up to 10 minutes. The secret is never printed.
"""
import argparse, hashlib, hmac, json, os, secrets, sys, time, urllib.error, urllib.request

BASE = os.environ.get("HM_BASE", "http://192.168.1.41:4849")
SECRET_FILE = os.path.expanduser("~/.config/jarvis/harbourmaster-api.secret")
STATE = os.path.expanduser("~/.local/state/jarvis/harbourmaster-session")
MAX_Q = 8000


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

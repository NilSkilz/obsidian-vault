#!/usr/bin/env python3
"""ai-ask: one-shot LLM call that prefers the cheap OpenAI API, falls back to Claude.

Tier 1 of Ops/AI Offload Plan.md (Rob said go, 2026-12-06). For narrow,
NON-PERSONAL, non-agentic judge calls (text in, text out, no tools). Anything
touching family, kink, money, health, mood or private vault areas stays on
Claude: don't route it through here.

Usage:  ai-ask.py [--model gpt-5-mini] [--claude-model sonnet] [--tag name] < prompt.txt
        ai-ask.py --spend          # this month's OpenAI spend via ai-ask

Budget: Rob set a HARD $5/month limit on the OpenAI account, shared with TTS
voice notes and image generation. ai-ask keeps its own ledger and stops using
OpenAI at SOFT_CAP (default $2.50) for the calendar month, falling back to
Claude, so it can never starve voice notes or trip the hard limit. Any OpenAI
error (incl. the hard limit, 429, timeout) also falls back to Claude.
Prints the answer on stdout; logs provider/tokens/cost to the spend ledger.
"""
import argparse, json, os, subprocess, sys, time, urllib.request, urllib.error
from datetime import datetime

STATE = os.path.expanduser("~/.local/state")
LEDGER = os.path.join(STATE, "jarvis-ai-ask-spend.tsv")
LOG = os.path.join(STATE, "jarvis-ai-ask.log")
ENV = os.path.expanduser("~/.config/jarvis/openai.env")
SOFT_CAP = float(os.environ.get("AI_ASK_SOFT_CAP", "2.50"))
# USD per 1M tokens (input, cached input, output). Checked 2026-12-06.
PRICES = {
    "gpt-5-mini": (0.25, 0.025, 2.00),
    "gpt-5-nano": (0.05, 0.005, 0.40),
    "gpt-5.4-mini": (0.75, 0.075, 4.50),
    "gpt-5.4-nano": (0.20, 0.02, 1.25),
}
CLAUDE = os.environ.get("CLAUDE_BIN") or os.path.expanduser("~/.local/bin/claude")


def log(msg):
    os.makedirs(STATE, exist_ok=True)
    with open(LOG, "a") as f:
        f.write(f"{datetime.now().isoformat(timespec='seconds')} {msg}\n")


def month_spend():
    ym = datetime.now().strftime("%Y-%m")
    total = 0.0
    try:
        for line in open(LEDGER):
            p = line.rstrip("\n").split("\t")
            if len(p) >= 7 and p[0].startswith(ym) and p[2] == "openai":
                total += float(p[6])
    except FileNotFoundError:
        pass
    return total


def ledger(tag, provider, model, tin, tout, cost):
    os.makedirs(STATE, exist_ok=True)
    with open(LEDGER, "a") as f:
        f.write(f"{datetime.now().isoformat(timespec='seconds')}\t{tag}\t{provider}\t{model}\t{tin}\t{tout}\t{cost:.5f}\n")


def openai_key():
    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key
    for line in open(ENV):
        if line.startswith("OPENAI_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("no OPENAI_API_KEY")


def ask_openai(prompt, model, timeout):
    body = {"model": model, "input": prompt, "reasoning": {"effort": "low"}}
    req = urllib.request.Request(
        "https://api.openai.com/v1/responses", data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {openai_key()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.load(r)
    text = "".join(c.get("text", "") for o in d.get("output", []) if o.get("type") == "message"
                   for c in o.get("content", []) if c.get("type") == "output_text")
    if not text.strip():
        raise RuntimeError(f"empty output (status={d.get('status')})")
    u = d.get("usage", {})
    tin, tout = u.get("input_tokens", 0), u.get("output_tokens", 0)
    cached = (u.get("input_tokens_details") or {}).get("cached_tokens", 0)
    pin, pcache, pout = PRICES.get(model, PRICES["gpt-5.4-mini"])
    cost = ((tin - cached) * pin + cached * pcache + tout * pout) / 1e6
    return text, tin, tout, cost


def ask_claude(prompt, model, timeout):
    r = subprocess.run([CLAUDE, "-p", prompt, "--model", model, "--dangerously-skip-permissions"],
                       capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL,
                       cwd="/data/memory")
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(f"claude rc={r.returncode}: {r.stderr[-300:]}")
    return r.stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gpt-5-mini")
    ap.add_argument("--claude-model", default="sonnet")
    ap.add_argument("--tag", default="adhoc")
    ap.add_argument("--timeout", type=int, default=300)
    ap.add_argument("--claude-only", action="store_true")
    ap.add_argument("--spend", action="store_true")
    a = ap.parse_args()
    if a.spend:
        print(f"ai-ask OpenAI spend {datetime.now():%Y-%m}: ${month_spend():.4f} (soft cap ${SOFT_CAP:.2f})")
        return 0
    prompt = sys.stdin.read()
    if not prompt.strip():
        print("ai-ask: empty prompt", file=sys.stderr); return 2

    if not a.claude_only and os.environ.get("AI_ASK_FORCE_CLAUDE") != "1":
        spent = month_spend()
        if spent >= SOFT_CAP:
            log(f"[{a.tag}] soft cap reached (${spent:.2f} >= ${SOFT_CAP:.2f}), using Claude")
        else:
            t0 = time.time()
            try:
                text, tin, tout, cost = ask_openai(prompt, a.model, a.timeout)
                ledger(a.tag, "openai", a.model, tin, tout, cost)
                log(f"[{a.tag}] openai {a.model} ok in {time.time()-t0:.1f}s, {tin}/{tout} tok, ${cost:.5f}")
                print(text); return 0
            except Exception as e:  # any OpenAI trouble -> Claude
                detail = e.read().decode()[:300] if isinstance(e, urllib.error.HTTPError) else str(e)[:300]
                log(f"[{a.tag}] openai FAILED, falling back to Claude: {detail}")
    try:
        text = ask_claude(prompt, a.claude_model, a.timeout * 3)
    except Exception as e:
        log(f"[{a.tag}] BOTH PROVIDERS FAILED (claude fallback: {e})")
        print(f"ai-ask: both providers failed: {e}", file=sys.stderr); return 1
    ledger(a.tag, "claude", a.claude_model, 0, 0, 0.0)
    log(f"[{a.tag}] claude {a.claude_model} ok")
    print(text); return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Device firmware updates in Home Assistant (Matter/IKEA, ESPHome, etc).

updates.sh already handles core, OS and add-ons through the Supervisor. This
covers every other `update.*` entity that's on: bulbs, plugs, sensors, the
dome. Added 2026-12-11 after Rob found 7 of them sitting in HA.

  ha-firmware-updates.py check   list pending device firmware, change nothing
  ha-firmware-updates.py apply   start installs (fire and forget: Matter OTA
                                 over Thread takes ages, HA finishes it)

Guard: an update whose device has a *_power sensor above POWER_GUARD_W is
skipped for the day, so a firmware reboot never cuts a running tumble dryer.
Entities in SKIP are never touched.
"""
import json, os, subprocess, sys, urllib.request

POWER_GUARD_W = 10.0
SKIP: set[str] = set()
HERE = os.path.dirname(os.path.abspath(__file__))


def env():
    out = {}
    with open(os.path.expanduser("~/.config/jarvis/ha.env")) as f:
        for line in f:
            if "=" in line:
                k, v = line.strip().split("=", 1)
                out[k] = v
    return out


E = env()


def rest(path, body=None, timeout=15):
    req = urllib.request.Request(
        E["HA_URL"] + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": "Bearer " + E["HA_TOKEN"], "Content-Type": "application/json"},
        method="POST" if body is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read() or b"null")


def registry():
    out = subprocess.run(
        [sys.executable, os.path.join(HERE, "ha_ws.py"), '{"type":"config/entity_registry/list"}'],
        capture_output=True, text=True, timeout=60, check=True,
    ).stdout.strip().splitlines()[-1]
    return {e["entity_id"]: e for e in json.loads(out)["result"]}


def pending():
    reg = registry()
    states = {s["entity_id"]: s for s in rest("/api/states")}
    power_by_device = {}
    for eid, e in reg.items():
        if eid.startswith("sensor.") and eid.endswith("_power") and e.get("device_id"):
            try:
                w = float(states.get(eid, {}).get("state"))
            except (TypeError, ValueError):
                continue
            power_by_device[e["device_id"]] = max(w, power_by_device.get(e["device_id"], 0.0))
    for eid, s in sorted(states.items()):
        if not eid.startswith("update.") or s["state"] != "on" or eid in SKIP:
            continue
        r = reg.get(eid, {})
        if r.get("platform") == "hassio":  # core/OS/add-ons: updates.sh owns these
            continue
        a = s["attributes"]
        yield eid, a, power_by_device.get(r.get("device_id"))


def main(mode):
    for eid, a, watts in pending():
        name = a.get("friendly_name", eid)
        ver = f'{a.get("installed_version")} -> {a.get("latest_version")}'
        if mode == "check":
            print(f"ha-firmware: {name} {ver}" + (" (installing)" if a.get("in_progress") else ""))
            continue
        if a.get("in_progress"):
            print(f"ha-firmware: {name} {ver} already installing")
            continue
        if watts is not None and watts > POWER_GUARD_W:
            print(f"ha-firmware: {name} skipped today, device drawing {watts:.0f} W")
            continue
        try:
            rest("/api/services/update/install", {"entity_id": eid}, timeout=8)
            print(f"ha-firmware: {name} {ver} install started")
        except Exception as ex:  # long-running installs block the call; timeout = started
            if "timed out" in str(ex):
                print(f"ha-firmware: {name} {ver} install started")
            else:
                print(f"NEEDS-ROB: ha-firmware {name} install failed: {ex}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "check")

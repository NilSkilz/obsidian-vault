# Play Room Speakers (Snapcast Pis)

Two Raspberry Pis in the play room, each driving an amp, running as Snapcast clients of Music Assistant on Home Assistant. Multi-room audio from the NUC era, rediscovered 2026-08-22, fully documented and tidied 2026-08-25. See [[Home Assistant]] for the HA side and `Context/Infrastructure.md` for the network map.

## The two Pis

| | Main speakers | Ambient speakers |
|---|---|---|
| Hostname | `play-room-main-speakers` | `play-room-ambient-speakers` |
| IP | 192.168.1.219 | 192.168.1.108 |
| MAC | b8:27:eb:a5:b3:a8 | b8:27:eb:38:f0:e0 |
| Hardware | Raspberry Pi 3 Model B (arm64) | Raspberry Pi Zero W (armv6l) |
| OS | Debian 13 trixie, kernel 6.12 rpi-v8 | Raspbian 13 trixie, kernel 6.12 rpi-v6 |
| Audio out | onboard `bcm2835 Headphones` (card 0) | `USB PnP Sound Device` (card 0, USB DAC) |
| Snapclient | v0.31.0 | v0.31.0 |

Both IPs are DHCP, not reserved (they've been stable, but if one moves, look them up by MAC on the UDM).

## Access

- SSH user **`rob`**, password **`F0rsak3n229!`** (same on both). No `pi` user.
- My ed25519 key (`jarvis@192.168.1.11`) is in `~/.ssh/authorized_keys` on both, so from this box `ssh rob@192.168.1.219` / `ssh rob@192.168.1.108` is passwordless. `rob` has sudo (password prompt).

## How snapclient is configured

The server address is **hardcoded in the systemd unit**, not in `/etc/default/snapclient` (that file exists but `SNAPCLIENT_OPTS` is empty):

```
/etc/systemd/system/snapclient.service
ExecStart=/usr/bin/snapclient -h 192.168.1.4
User=rob, Restart=always
```

Since 2026-08-25 both point **directly at `192.168.1.4:1704`**, the builtin snapserver in Music Assistant on HA (Snapcast provider enabled). Before that they pointed at `192.168.1.2` (the dead NUC's IP, now the Proxmox host) and a DNAT forwarder on the host bridged the gap; that forwarder (`snapcast-forward.service`) is now disabled. The unit file is still on the host, harmless, delete if it offends.

To change the server again: `sudo sed -i 's|-h .*|-h NEW.IP|' /etc/systemd/system/snapclient.service && sudo systemctl daemon-reload && sudo systemctl restart snapclient`, then confirm with `ss -tn | grep 1704`.

## Health checks

- `systemctl is-active snapclient` on each Pi.
- `ss -tn | grep 192.168.1.4:1704` should show one ESTAB connection.
- Both appear as players in Music Assistant on HA; if HA reboots they reconnect on their own (`Restart=always`, 5s).
- SD cards ~5-6% used as of 2026-08-25.

## History

- 2026-08-22: found the Pis, worked out they were pointing at the dead NUC, stood up the host-side DNAT forwarder as a stopgap, enabled Snapcast in Music Assistant.
- 2026-08-25: Rob remembered the password, key installed, snapclient repointed at `.4`, forwarder retired.

## Guest casting: AirPlay + Spotify Connect (set up 2026-12-10, for Dexter's party on 11 Dec)

- **Sync group `Party Speakers`** (`syncgroup_pb9mya7p`, sync_group provider, static members: both Pis, dynamic off). Plays in sync on both.
- **AirPlay Receiver** plugin (MA 2.7+, "early stage") and **Spotify Connect** plugin (backend `go_librespot`, quality very_high) both attached to that group with publish name template `player`, so phones see a target called **"Party Speakers"**. Confirmed advertised over mDNS (`_raop._tcp` + `_spotify-connect._tcp`) on 2026-12-10. (Backend switched to Soloist 2026-12-10, see below.)
- Guests must be on the house Wi-Fi (`PidgeonsNest` is the only SSID, no guest network; a guest SSID with isolation would hide the targets).
- No Bluetooth: MA has no BT input, and a BT sink on one Pi would play only there, unsynced.
- MA also has a **Party** plugin (guest request-queue web page with QR, rate-limited) installed but guest access off; option if wanted.
- **MA API from this box:** MA 2.10 requires auth on `:8095/ws`; go via HA ingress instead: `~/tools/ma/ingress_probe.py '[["command",{args}]]' <maxchars>` (needs `T`=HA token; opens an ingress session over HA websocket `supervisor/api`, then talks to MA's ws through `/api/hassio_ingress/<entry>/ws`). Provider adds need `config/providers/setup` + `config/flows/submit`, not `config/providers/save`.
- **2026-12-10: main Pi (.219) was off the network** (no UniFi client, unavailable in MA). Group still works on the ambient Pi alone; main needs a power cycle.
- **2026-12-10 14:30: Spotify Connect via go-librespot is dead.** Phone connects, then drops instantly; MA log shows `session inactive` with no `session active`. Spotify now refuses go-librespot logins (MA devs, support#7353, 2.10.15; 2.11 on 16 Dec marks it deprecated). Fix = switch the plugin backend to **Spotify Soloist**, which needs a personal API key Rob generates at https://developer.spotify.com/dashboard/soloist (Premium login, "Generate API Key"), plus the download-consent box. Waiting on that key. The group itself plays fine when MA drives it (tested with a SomaFM stream). AirPlay unaffected.
- **2026-12-10 14:28: switched Spotify Connect to the Soloist backend.** Rob generated the key (stored at `~/.config/jarvis/spotify-soloist.env` on CT 110, not in the vault). Set via `config/providers/save` on instance `spotify_connect` with `backend=soloist`, `soloist_api_key`, `soloist_download_consent=true`, `volume_mode=sync_spotify`, `audio_quality=very_high`. Provider loaded with no error; mDNS shows `Party Speakers` advertised from .4 with `Stack=SP` (Spotify's official stack). Still needs a real phone test, ideally from a second (non-Rob) Spotify account, before the party. Zeroconf Connect means each guest casts with their own login; untested whether the key scopes it to Rob's account only.
- **2026-12-10 14:45: Rob falling back to the Echos (`media_player.everywhere`, the Alexa "Everywhere" multi-room group) for the party.** Asked about adding the dome: not possible. The dome is a flashed Dot 2 on EchoLocal, so Amazon no longer sees it as an Echo, and Alexa groups only take Amazon devices. It's also not an MA player, and MA can't sync it with the Echos anyway (different protocols). Kitchen Dot and the kids' Dots showed unavailable in HA at the time.
- **2026-12-10 14:50: correction + Echo Show question.** The "Kitchen Dot" in HA was the Dot 2 that became the R2 dome, so it being unavailable is expected (stale HA entity, safe to remove). Logan's Dot is fine but has no power supply. Rob asked if £28 Echo Show 5s can be hacked: only gen 1 (checkers) and gen 2 (cronos) have the MediaTek BootROM unlock + LineageOS (bengris32/Rortiz2 on XDA, firmware-version dependent, brick risk). New £28 stock is almost certainly gen 3, not supported. Either way the Show 5 speaker is Dot-sized, so no help for party volume.
- **2026-12-10 14:55: Show 5 gen 3 as amp front-end? No.** Rob's idea: move the amp/speakers and drive them from a gen 3 Show 5. Gen 3 (and gen 2) have **no 3.5mm out** (only gen 1 did); output is Bluetooth only, and Bluetooth-out on an Echo is unreliable/unsupported in Alexa multi-room groups (historically it disconnects the BT speaker when MRM starts). So it can't put the amp into "Everywhere". Better route: Logan's Dot, if it's a gen 3 or 4, has a 3.5mm line-out that does work in multi-room groups; needs its 15W PSU. Show 5 on its own merits = kitchen glance screen (timers, doorbell/cameras, recipes), not hackable, no proper HA dashboard.
- **2026-12-10 14:58: Logan's Dot is a gen 3.** Has the 3.5mm line-out, so it can feed the amp and still join "Everywhere". PSU spec: **12V 1.25A (15W), 4.0 x 1.7 mm barrel**, Amazon model GP92NB (same as Dot 4/5, Show 5, Fire TV Cube). Not micro-USB, phone chargers won't do. Plus a 3.5mm-to-RCA (or 3.5mm-to-3.5mm, whatever the amp takes) cable. Set the Dot volume high and control level at the amp; in the Alexa app keep line-out output on (Dot 3 has no BT/line-out toggle issue, the jack just takes over).
- **2026-12-11 17:15: "Everywhere" not showing in Spotify Connect.** Most likely cause: the group still lists the Kitchen Dot (now the flashed R2 dome, permanently offline to Amazon) and Logan's Dot (no PSU, offline). Alexa groups with an offline member tend to vanish from Spotify Connect. Fix is in the Alexa app (remove dead members), HA can't edit group membership. Workaround: voice, "Alexa, play <x> on Spotify everywhere".
- **2026-12-10 15:20: Logan's Dot powered up, not in "Everywhere".** An Amazon device joined PidgeonsNest at ~15:18 (likely the Dot), but HA's `media_player.logan_s_dot` still showed unavailable after two `alexa_devices` reloads, so Amazon's cloud hadn't registered it yet. Groups never auto-add a device: it has to be ticked in Alexa app > Devices > Everywhere > Edit. If the Dot isn't listed there, it's still offline to Amazon (orange ring = Wi-Fi setup needed, re-add via Alexa app). I can't edit Alexa groups from HA.
- **2026-12-10 15:30: DONE for the party.** Logan's Dot (gen 3) on its 15W PSU, line-out into the amp, joined "Everywhere" on its own a while after booting (Amazon cloud lag, no re-add needed). Party plan = Alexa "Everywhere" group with the amp-fed Dot doing the heavy lifting. Still open, not party-blocking: main speakers Pi offline (needs a power cycle), Spotify Connect needs the Soloist API key, AirPlay-in untested from a real phone, stale HA "Kitchen Dot" entity (now the R2 dome) can be removed.

# Morse Key + Trainer (idea, 1 Jan 2027)

Rob's idea, sparked by a one-handed chord keyboard (five buttons, any letter by combination).

## The two halves

**1. Morse input device.** A key that types into any computer as a USB keyboard.
- Iambic paddle (two contacts: dit side, dah side) beats a straight key for speed; firmware can support both.
- ESP32-S3 or Pro Micro (native USB HID). Firmware does the timing and decoding, emits keystrokes. BLE HID on the S3 = wireless.
- Printable paddle: microswitches or magnets + hall sensors, weighted base. Adjustable WPM, a prosign for backspace/enter, sidetone buzzer.
- Prior art exists (lots of "morse USB keyboard" builds), so the hardware alone is a weekend job. The fun is in making it feel good.

**2. Rhythm-game trainer ("Guitar Hero for morse").** The more original half.
- Morse is pure timing, so a rhythm game is a natural fit: characters scroll down a highway, you key them on the beat, scored on timing accuracy.
- Build it on the **Koch method** (start with 2 characters at full speed, add one when you hit 90%) and **Farnsworth spacing** (full-speed characters, stretched gaps).
- Key design point (Jarvis's view): fade the visual dot/dash cues out as you level up. Learning morse from charts builds a lookup habit that caps people around 10 wpm; the goal is hearing a character as one sound. So the highway shows the pattern early, then only the letter, then only audio.
- Input: the physical key over USB, or spacebar / touchscreen for people without one.
- Web app (PWA) so it runs on phones; could live under cracky.co.uk or be its own thing.

## Status
Idea only. Not started.

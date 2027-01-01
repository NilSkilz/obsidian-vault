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

## Buttonless input options (1 Jan 2027)
Rob asked about sensing taps without buttons.
- **Capacitive touch:** ESP32 has built-in touch pins. Two copper/foil pads under a printed shell = a paddle with no moving parts. Cheapest, silent, easiest first try.
- **Piezo discs:** detect a finger tap on any surface (desk, wood block). Good for straight-key style, less good at holds.
- **IMU ring/glove:** LIS3DH / ADXL345 have hardware tap detection. Dit vs dah by tap vs hold is awkward; two fingers = two sensors works.
- **Commercial prior art:** Tap Strap (finger-tap chord wearable, does exactly the chord-keyboard idea); Meta's EMG wristband reads finger intent from the forearm.
- **Camera:** MediaPipe hand tracking in the browser. Zero hardware, could be a mode in the trainer itself, but latency fights rhythm scoring.
- Jarvis pick: capacitive pads on the ESP32-S3. Same board, same firmware, swap microswitches for touch pins.

## Existing morse games (checked 1 Jan 2027)
Crowded field of small apps: Morse Mania (270 levels, the established one), Morse Code Learner (has a "rhythm" repeat-the-pattern mode), Word Blitz, Morse Dot, Talari, DotDash (Koch + adaptive speed), Morse Command (ear-first). LCWO.net is the classic free Koch trainer. None found doing a proper note-highway rhythm game scored on timing, so that angle still looks open.


## Reference: Children of Men "Kubris" rig (added 1 Jan 2027)
Rob's actual target look. Nigel's son Alex plays "Kubris" (Tetris x Rubik's cube, designed by Mark Coleran) via small plastic discs on his fingertips, thin black wires running back to a wrist-worn unit, fingers twitching in the air. Writeup: https://scifiinterfaces.com/category/children-of-men-2007/
Build translation: flex sensors or a tiny IMU per fingertip, wired to an ESP32-S3 on the back of the hand/wrist, BLE HID out. Tap Strap 2 is the off-the-shelf nearest: https://shop.tapwithus.com/products/tapwithus-tap-strap-2-wearable-keyboard-mouse-air-gesture-controller (~$99, open SDK, remappable).

## Twitch sensing, no Tap Strap (1 Jan 2027)
Rob: Tap Strap is overkill; wants finger twitches, **index = dah, middle = dit**.
- Key insight: one finger per symbol means the sensor only has to catch the *onset* of a twitch, not hold duration. Firmware does the timing (gap between twitches = letter/word break). That opens up sensors that are bad at duration.
- **Jarvis pick: flex sensors** on the back of the index and middle finger (fingerless glove or printed clips). Analog in, threshold with hysteresis, a few ms debounce. Two resistors + two ADC pins on the ESP32-S3. Commercial 2.2" strips ~£8-10 each, or DIY for pennies with Velostat sandwiched in conductive tape.
- Option B: tiny IMU on each fingernail (the Kubris-disc look). Detect the flick as an accel spike. More wires, more tuning.
- Option C: EMG (MyoWare) on the forearm, the "pure twitch" version with nothing on the fingers. Index vs middle separation through surface EMG is unreliable with hobby sensors and ~£40/channel. Cool, not first.
- Calibration step on startup: "twitch index, twitch middle" sets per-user thresholds.
- Trainer bonus: rest hand on desk, trainer could also read the same glove.

## Status
Idea only. Not started.

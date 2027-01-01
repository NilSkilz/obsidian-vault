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

## Wristband version: cheap EMG vs pressure band (1 Jan 2027)
Rob: MyoWare looks cool, any cheap Chinese version, ideally a wrist bracelet.
- **Catch with EMG at the wrist:** the finger muscles live in the forearm; the wrist is mostly tendon, so surface EMG there is weak. Real EMG setups sit a hand-width below the elbow (uMyo finger builds: two units near the elbow for fingers, one at the wrist for the thumb).
- **Cheap EMG options:** generic "EMG muscle sensor" boards on AliExpress (MyoWare v1 clones, single channel, snap-electrode leads), roughly £5-15 but quality is a lottery (even genuine MyoWare 2.0 sales are paused at SparkFun with reviews of dead units). Seeed Grove EMG Detector (~£25, the respectable budget one). **uMyo** by Ultimate Robotics: open-source, wireless, ~$39/channel, dry-electrode bracelet option, the closest to a hobby Myo. gForce (OYMotion) 8-channel armband exists but is expensive/backordered. Rob's TENS gel pads fit snap-electrode leads for testing.
- **Jarvis pick for the bracelet: force myography (FMG).** A ring of 4-6 force sensors (FSRs, or DIY Velostat pads) inside a snug wristband reads the tendons bulging when a finger moves. MIT's WristFlex did finger-pinch detection this way; an open-source FSR armband (github.com/newdexterity/FMGinterface) beat raw EMG on gestures. Cheap (FSRs ~£2-5 each, Velostat pennies), no gel, no noise, ESP32-S3 ADC pins. Index vs middle = different tendon pattern, learned in the calibration step (simple nearest-pattern classifier, not ML-heavy). Most "bracelet" of all the options.
- Plan if built: prototype FMG band first (cheap, quick), one £10 clone EMG board alongside for the fun of it.

## Status
Idea only. Not started.

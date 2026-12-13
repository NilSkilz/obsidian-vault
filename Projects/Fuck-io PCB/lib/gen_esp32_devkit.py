import uuid, sys
from build123d import *
out = sys.argv[1]
L = ["EN","VP_GPIO36","VN_GPIO39","GPIO34","GPIO35","GPIO32","GPIO33","GPIO25","GPIO26","GPIO27","GPIO14","GPIO12","GPIO13","GND","VIN"]
R = ["GPIO23","GPIO22","TX0_GPIO1","RX0_GPIO3","GPIO21","GPIO19","GPIO18","GPIO5","TX2_GPIO17","RX2_GPIO16","GPIO4","GPIO2","GPIO15","GND","3V3"]
P = 2.54
def types(n):
    if n in ("GND",): return "power_in"
    if n in ("VIN","3V3"): return "power_in"
    if n in ("VP_GPIO36","VN_GPIO39","GPIO34","GPIO35"): return "input"
    return "bidirectional"
# ---- symbol
pins=[]
for i,n in enumerate(L):
    y = 17.78 - i*P
    pins.append(f'(pin {types(n)} line (at -12.7 {y:.2f} 0) (length 2.54) (name "{n}" (effects (font (size 1.27 1.27)))) (number "{i+1}" (effects (font (size 1.27 1.27)))))')
for i,n in enumerate(R):
    y = 17.78 - i*P
    hidden = " hide" if False else ""
    pins.append(f'(pin {types(n)} line (at 12.7 {y:.2f} 180) (length 2.54) (name "{n}" (effects (font (size 1.27 1.27)))) (number "{i+16}" (effects (font (size 1.27 1.27)))))')
sym = f'''(kicad_symbol_lib (version 20231120) (generator "jarvis") (generator_version "1.0")
  (symbol "ESP32_DevKit_HW-394_30pin" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)
    (property "Reference" "U" (at 0 21.59 0) (effects (font (size 1.27 1.27))))
    (property "Value" "ESP32_DevKit_HW-394_30pin" (at 0 -21.59 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "fuckio:ESP32_DevKit_30pin_W25.40mm" (at 0 -24.13 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "HW-394 ESP32 DevKit V1, WROOM-32, 30 pin, USB-C, CH340C. Pin 1 = EN, left row top to bottom 1-15, right row top to bottom 16-30 (antenna up, USB down, components up)" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "ESP32_DevKit_HW-394_30pin_0_1"
      (rectangle (start -10.16 20.32) (end 10.16 -20.32) (stroke (width 0.254) (type default)) (fill (type background)))
    )
    (symbol "ESP32_DevKit_HW-394_30pin_1_1"
      {chr(10).join("      "+p for p in pins)}
    )
  )
)
'''
open(f"{out}/lib/fuckio.kicad_sym","w").write(sym)
# ---- footprints (two row spacings)
BW, BL = 28.3, 51.5   # board width/length, measure yours
def fp(W):
    name = f"ESP32_DevKit_30pin_W{W:.2f}mm"
    x0, x1 = -W/2, W/2
    y_top = -7*P   # pin1 row top, centred
    pads=[]
    for i in range(15):
        y = y_top + i*P
        sh = "rect" if i==0 else "circle"
        pads.append(f'(pad "{i+1}" thru_hole {sh} (at {x0:.3f} {y:.3f}) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))')
        pads.append(f'(pad "{i+16}" thru_hole circle (at {x1:.3f} {y:.3f}) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))')
    # board outline: pins centred lengthwise-ish; antenna end at top. DOIT: header block offset toward USB end
    by0 = -BL/2 - 2.0; by1 = BL/2 - 2.0   # antenna end extends further past pin 1
    bx = BW/2
    return name, f'''(footprint "{name}" (version 20240108) (generator "jarvis") (generator_version "1.0") (layer "F.Cu")
  (descr "HW-394 ESP32 DevKit V1 30 pin in 2x15 female headers, row spacing {W:.2f}mm. Antenna at top, keep copper/ground pour out of the antenna keepout.")
  (tags "ESP32 DevKit 30pin HW-394")
  (property "Reference" "REF**" (at 0 {by0-1.5:.2f} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (property "Value" "{name}" (at 0 {by1+1.5:.2f} 0) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))
  (attr through_hole)
  (fp_rect (start {-bx:.2f} {by0:.2f}) (end {bx:.2f} {by1:.2f}) (stroke (width 0.1) (type default)) (fill none) (layer "F.Fab"))
  (fp_rect (start {-bx-0.25:.2f} {by0-0.25:.2f}) (end {bx+0.25:.2f} {by1+0.25:.2f}) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))
  (fp_rect (start {-bx-0.1:.2f} {by0-0.1:.2f}) (end {bx+0.1:.2f} {by1+0.1:.2f}) (stroke (width 0.12) (type default)) (fill none) (layer "F.SilkS"))
  (fp_rect (start -9 {by0:.2f}) (end 9 {by0+6.5:.2f}) (stroke (width 0.1) (type dash)) (fill none) (layer "Dwgs.User"))
  (fp_text user "ANTENNA KEEPOUT" (at 0 {by0+3.2:.2f} 0) (layer "Dwgs.User") (effects (font (size 0.8 0.8) (thickness 0.12))))
  (fp_text user "USB" (at 0 {by1-1.5:.2f} 0) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))
  (fp_circle (center {x0-1.8:.2f} {y_top:.2f}) (end {x0-1.5:.2f} {y_top:.2f}) (stroke (width 0.3) (type default)) (fill solid) (layer "F.SilkS"))
  {chr(10).join("  "+p for p in pads)}
  (model "${{KIPRJMOD}}/lib/3d/ESP32_DevKit_HW-394_W{W:.2f}.step" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))
)
''', by0, by1, x0, x1, y_top
for W in (25.40, 22.86):
    name, txt, by0, by1, x0, x1, y_top = fp(W)
    open(f"{out}/lib/fuckio.pretty/{name}.kicad_mod","w").write(txt)
    # ---- 3D: KiCad coords y down; build in KiCad XY with y flipped (STEP y up => -y)
    HH = 8.5   # female header height, devkit sits on top of headers
    parts=[]
    # female headers on carrier
    for x in (x0, x1):
        parts.append(Pos(x, -(y_top+7*P), HH/2) * Box(2.54, 15*P, HH))
    # devkit PCB
    zb = HH + 2.5  # male header plastic spacer
    pcb = Pos(0, -((by0+by1)/2), zb+0.8) * Box(BW, by1-by0, 1.6)
    parts.append(pcb)
    # male header plastic strips under pcb
    for x in (x0, x1):
        parts.append(Pos(x, -(y_top+7*P), HH+1.25) * Box(2.54, 15*P, 2.5))
    # WROOM module (can + antenna pcb) at antenna end
    mz = zb+1.6
    parts.append(Pos(0, -(by0+25.5/2), mz+0.5) * Box(18, 25.5, 1.0))
    parts.append(Pos(0, -(by0+6.5+18/2+0.5), mz+1.0+1.2) * Box(16, 18, 2.4))
    # USB-C
    parts.append(Pos(0, -(by1-3.6), mz+1.6) * Box(9.0, 7.3, 3.2))
    # buttons
    for x in (-8.5, 8.5):
        parts.append(Pos(x, -(by1-4), mz+1) * Box(4, 3, 2))
    # CH340C + reg
    parts.append(Pos(0, -(by1-14), mz+0.8) * Box(5, 10, 1.6))
    parts.append(Pos(-7, -(by1-15), mz+0.75) * Box(3.5, 6.5, 1.5))
    asm = Compound(children=parts)
    export_step(asm, f"{out}/lib/3d/ESP32_DevKit_HW-394_W{W:.2f}.step")
print("ok")

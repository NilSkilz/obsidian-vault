#!/usr/bin/env python3
"""One-shot generator for the first-draft Fuck-io carrier schematic (13 Dec 2026).

Writes fuckio-carrier.kicad_sch. Every pin gets a short wire stub ending in a net
label or power symbol, so the netlist is exact and Rob can tidy the drawing by
hand in KiCad afterwards. Once he starts editing by hand, DON'T re-run this: it
overwrites the schematic.

Run: python3 lib/gen_schematic.py   (from the project dir; needs KiCad 9 libs in
/usr/share/kicad/symbols)
"""
import math, os, re, uuid

SYMDIR = '/usr/share/kicad/symbols'
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
OUT = os.path.join(PROJ, 'fuckio-carrier.kicad_sch')
SCH_UUID = '4ddd2100-fa5a-4c3b-81a6-2dfe6c5a86c1'
STUB = 2.54

def U(): return str(uuid.uuid4())

def block(text, name):
    m = re.search(r'\(symbol "%s"\s' % re.escape(name), text)
    i = m.start(); d = 0
    for j in range(i, len(text)):
        if text[j] == '(': d += 1
        elif text[j] == ')':
            d -= 1
            if d == 0: return text[i:j+1]

PIN_RE = re.compile(r'\(pin (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)\s*\(length ([\d.]+)\)(?:\s*\(hide yes\))?\s*\(name "([^"]*)".*?\(number "([^"]*)"', re.S)

_libcache = {}
def libsym(lib_id):
    lib, name = lib_id.split(':')
    if lib_id not in _libcache:
        path = os.path.join(HERE, 'fuckio.kicad_sym') if lib == 'fuckio' else os.path.join(SYMDIR, lib + '.kicad_sym')
        b = block(open(path).read(), name)
        pins = {}
        for typ, x, y, a, ln, pname, num in PIN_RE.findall(b):
            # skip De Morgan alternates (unit style 2); none of ours use them
            pins[num] = (float(x), float(y), int(a), pname)
        embedded = b.replace('(symbol "%s"' % name, '(symbol "%s"' % lib_id, 1)
        _libcache[lib_id] = (embedded, pins)
    return _libcache[lib_id]

items = []          # raw s-expr strings for wires/labels/flags
symbols = []        # placed symbols
refcount = {}

def rot(x, y, r):
    c, s = round(math.cos(math.radians(r))), round(math.sin(math.radians(r)))
    return x*c - y*s, x*s + y*c

def g(v):  # snap to 0.01 to kill float fuzz
    v = round(v, 2)
    return ('%.2f' % v).rstrip('0').rstrip('.') if v != int(v) else str(int(v))

def snap(v): return round(round(v / 1.27) * 1.27, 2)

def place(lib_id, x, y, ref, value, footprint='', nets=None, r=0, desc=None, fields=None):
    x, y = snap(x), snap(y)
    emb, pins = libsym(lib_id)
    power = lib_id.startswith('power:')
    props = [('Reference', ref, True), ('Value', value, False), ('Footprint', footprint, True), ('Datasheet', '', True)]
    if desc: props.append(('Description', desc, True))
    for k, v in (fields or {}).items(): props.append((k, v, True))
    s = {'lib_id': lib_id, 'x': x, 'y': y, 'r': r, 'props': props, 'pins': pins, 'power': power, 'uuid': U()}
    symbols.append(s)
    for num, net in (nets or {}).items():
        px, py, pa, _ = pins[num]
        rx, ry = rot(px, py, r)
        ex, ey = x + rx, y - ry                          # pin end, schematic coords (y down)
        out = (pa + 180 + r) % 360                       # outward direction, symbol space
        dx, dy = rot(STUB, 0, out); dy = -dy
        sx, sy = ex + dx, ey + dy
        if net is None:
            items.append('(no_connect (at %s %s) (uuid "%s"))' % (g(ex), g(ey), U()))
            continue
        items.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))' % (g(ex), g(ey), g(sx), g(sy), U()))
        dirn = {0: 'R', 90: 'U', 180: 'L', 270: 'D'}[out]
        if net in POWER:
            powsym(net, sx, sy, dirn)
        else:
            ang = {'R': 0, 'U': 90, 'L': 180, 'D': 270}[dirn]
            just = 'left bottom' if ang in (0, 90) else 'right bottom'
            items.append('(label "%s" (at %s %s %d) (fields_autoplaced yes) (effects (font (size 1.27 1.27)) (justify %s)) (uuid "%s"))' % (net, g(sx), g(sy), ang, just, U()))
    return s

POWER = {'+48V': 'power:+48V', '+5V': 'power:+5V', '+3V3': 'power:+3V3', 'GND': 'power:GND'}
pwr_n = [0]
def powsym(net, x, y, dirn):
    pwr_n[0] += 1
    up = net != 'GND'
    # rotate the symbol so it points away from the stub
    r = ({'U': 0, 'D': 180, 'L': 90, 'R': 270} if up else {'D': 0, 'U': 180, 'L': 270, 'R': 90})[dirn]
    place(POWER[net], x, y, '#PWR%02d' % pwr_n[0], net, r=r)

flg_n = [0]
def flag(x, y, net, dirn='U'):
    """PWR_FLAG on a net: flag pointing up, joined by a short wire to a label/power symbol below."""
    flg_n[0] += 1
    x, y = snap(x), snap(y)
    place('power:PWR_FLAG', x, y, '#FLG%02d' % flg_n[0], 'PWR_FLAG')
    sy = y + STUB
    items.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid "%s"))' % (g(x), g(y), g(x), g(sy), U()))
    if net in POWER: powsym(net, x, sy, 'D')
    else: items.append('(label "%s" (at %s %s 270) (effects (font (size 1.27 1.27)) (justify right bottom)) (uuid "%s"))' % (net, g(x), g(sy), U()))

def text(s, x, y, size=1.27, bold=False):
    b = ' bold' if bold else ''
    items.append('(text "%s" (exclude_from_sim no) (at %s %s 0) (effects (font (size %s %s)%s) (justify left bottom)) (uuid "%s"))' % (s, g(x), g(y), size, size, b, U()))

# ---------------- footprints ----------------
FP_TB2 = 'Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_2-G-5,08_1x02_P5.08mm_Horizontal'
FP_TB8 = 'Connector_Phoenix_MSTB:PhoenixContact_MSTBA_2,5_8-G-5,08_1x08_P5.08mm_Horizontal'
FP_R = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
FP_C = 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
FP_CP = 'Capacitor_THT:CP_Radial_D6.3mm_P2.50mm'
FP_D = 'Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal'
FP_LED = 'LED_THT:LED_D5.0mm'
FP_DIP = 'Package_DIP:DIP-20_W7.62mm_Socket'
FP_XH2 = 'Connector_JST:JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical'
FP_XH3 = 'Connector_JST:JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical'
FP_BUCK = 'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical'
FP_ADS = 'Connector_PinSocket_2.54mm:PinSocket_1x10_P2.54mm_Vertical'

# ---------------- 1. power block ----------------
text('1. POWER: 48V in -> buck -> +5V, diode into DevKit VIN', 20, 22, 2, True)
place('Connector:Screw_Terminal_01x02', 30, 40, 'J1', '48V_IN', FP_TB2, {'1': '+48V', '2': 'GND'}, desc='48V from the PSU, pluggable 5.08mm')
flag(20, 52, '+48V'); flag(30, 52, 'GND')
place('Connector_Generic:Conn_01x04', 70, 40, 'J2', 'BUCK_XL7015', FP_BUCK,
      {'1': '+48V', '2': 'GND', '3': '+5V', '4': 'GND'},
      desc='Placeholder for the XL7015 buck module: 1 IN+, 2 IN-, 3 OUT+, 4 OUT-. Redraw as a real module footprint once measured. Set output to 5.2V.')
flag(60, 52, '+5V')
place('Device:C_Polarized', 95, 40, 'C1', '100uF 16V', FP_CP, {'1': '+5V', '2': 'GND'})
place('Device:C', 105, 40, 'C2', '100nF', FP_C, {'1': '+5V', '2': 'GND'})
place('Device:D_Schottky', 125, 40, 'D1', '1N5819', FP_D, {'2': '+5V', '1': 'VIN_ESP'},
      desc='Stops USB and the buck back-feeding each other when flashing in place')
flag(140, 52, 'VIN_ESP')
place('Device:R', 155, 40, 'R1', '1k', FP_R, {'1': '+5V', '2': 'PWR_LED'})
place('Device:LED', 168, 40, 'D2', 'GREEN', FP_LED, {'2': 'PWR_LED', '1': 'GND'}, desc='Hardwired power LED')

# ---------------- 2. ESP32 ----------------
text('2. ESP32 DevKit (HW-394) on female headers', 40, 82, 2, True)
place('fuckio:ESP32_DevKit_HW-394_30pin', 70, 115, 'U1', 'ESP32_DevKit_HW-394', 'fuckio:ESP32_DevKit_30pin_W25.40mm', {
    '1': None, '2': None, '3': None,
    '4': 'SENSE_ADC',      # GPIO34, ADC1, sensor via 2:1 divider
    '5': 'ESTOP_SENSE',    # GPIO35, input only, E-stop loop state
    '6': 'DRV_ALM',        # GPIO32, driver alarm
    '7': 'ENDSTOP',        # GPIO33
    '8': 'STEP_3V3',       # GPIO25
    '9': 'DIR_3V3',        # GPIO26
    '10': 'ENA_3V3',       # GPIO27
    '11': None, '12': None, '13': None,
    '14': 'GND', '15': 'VIN_ESP',
    '16': None, '17': 'I2C_SCL', '18': None, '19': None, '20': 'I2C_SDA',
    '21': None, '22': None, '23': None, '24': None, '25': None,
    '26': 'LED_3V3',       # GPIO4
    '27': None, '28': None, '29': 'GND', '30': '+3V3'})
flag(110, 140, '+3V3')

# ---------------- 3. level shifter ----------------
text('3. 74HCT245 level shifter, A->B fixed, always enabled', 160, 82, 2, True)
place('74xx:74LS245', 200, 115, 'U2', '74HCT245', FP_DIP, {
    '2': 'STEP_3V3', '3': 'DIR_3V3', '4': 'ENA_3V3', '5': 'LED_3V3',
    '6': 'GND', '7': 'GND', '8': 'GND', '9': 'GND',
    '1': '+5V',            # A->B: high = A to B
    '19': 'GND',           # CE (OE#) low = enabled
    '20': '+5V', '10': 'GND',
    '18': 'STEP_5V', '17': 'DIR_5V', '16': 'ENA_5V', '15': 'LED_5V',
    '14': None, '13': None, '12': None, '11': None},
    desc='74LS245 symbol, fit a 74HCT245 (same pinout; HCT accepts 3.3V as high). Socketed.')
place('Device:C', 225, 95, 'C3', '100nF', FP_C, {'1': '+5V', '2': 'GND'}, desc='U2 decoupling, place next to pin 20')

# ---------------- 4. driver + E-stop ----------------
text('4. HBS57 driver signals + E-stop loop', 255, 82, 2, True)
place('Connector:Screw_Terminal_01x08', 285, 110, 'J3', 'DRIVER', FP_TB8, {
    '1': 'STEP_5V', '2': 'GND', '3': 'DIR_5V', '4': 'GND',
    '5': 'ENA_LOOP', '6': 'GND', '7': 'DRV_ALM', '8': 'GND'},
    desc='To HBS57: 1 PUL+, 2 PUL-, 3 DIR+, 4 DIR-, 5 ENA+, 6 ENA-, 7 ALM+, 8 ALM-')
place('Connector:Screw_Terminal_01x02', 285, 140, 'J4', 'ESTOP_LOOP', FP_TB2, {'1': 'ENA_5V', '2': 'ENA_LOOP'},
      desc='Box E-stop and pendant (GX12) in series, NC contacts. CHECK HBS57 ENA polarity: open loop must = disabled')
place('Device:R', 265, 160, 'R2', '15k', FP_R, {'1': 'ENA_LOOP', '2': 'ESTOP_SENSE'}, desc='E-stop sense divider top')
place('Device:R', 275, 160, 'R3', '22k', FP_R, {'1': 'ESTOP_SENSE', '2': 'GND'}, desc='E-stop sense divider bottom, 5V -> ~3.0V')
place('Device:R', 290, 160, 'R4', '10k', FP_R, {'1': '+3V3', '2': 'DRV_ALM'}, desc='ALM pull-up (driver alarm is open collector)')

# ---------------- 5. sensor + ADC ----------------
text('5. Pressure sensor (XGZP6847A, 0.5-4.5V) + ADS1115', 20, 172, 2, True)
place('Connector_Generic:Conn_01x03', 30, 195, 'J5', 'SENSOR', FP_XH3, {'1': '+5V', '2': 'SENSOR_OUT', '3': 'GND'},
      desc='JST-XH to the XGZP6847A board: 1 5V, 2 OUT, 3 GND')
place('Device:C', 45, 195, 'C5', '100nF', FP_C, {'1': '+5V', '2': 'GND'}, desc='Sensor supply decoupling')
place('Device:R', 65, 190, 'R5', '10k', FP_R, {'1': 'SENSOR_OUT', '2': 'SENSE_ADC'}, desc='2:1 divider top')
place('Device:R', 75, 200, 'R6', '10k', FP_R, {'1': 'SENSE_ADC', '2': 'GND'}, desc='2:1 divider bottom, 4.5V -> 2.25V')
place('Device:C', 85, 200, 'C6', '100nF', FP_C, {'1': 'SENSE_ADC', '2': 'GND'}, desc='Low-pass with the divider, ~300Hz')
place('Connector_Generic:Conn_01x10', 120, 200, 'J6', 'ADS1115', FP_ADS, {
    '1': '+3V3', '2': 'GND', '3': 'I2C_SCL', '4': 'I2C_SDA', '5': 'GND',
    '6': None, '7': 'SENSE_ADC', '8': None, '9': None, '10': None},
    desc='ADS1115 breakout socket: VDD GND SCL SDA ADDR ALRT A0 A1 A2 A3 (check against the module silkscreen). ADDR to GND = 0x48')

# ---------------- 6. LEDs + endstop ----------------
text('6. Status LEDs (PL9823 chain) + endstop', 170, 172, 2, True)
place('Device:R', 185, 195, 'R7', '330R', FP_R, {'1': 'LED_5V', '2': 'LED_DOUT'}, desc='Series resistor on the LED data line')
place('Connector_Generic:Conn_01x03', 210, 195, 'J7', 'STATUS_LEDS', FP_XH3, {'1': '+5V', '2': 'LED_DOUT', '3': 'GND'},
      desc='JST-XH lead to the 3 PL9823 panel LEDs: 1 5V, 2 DIN, 3 GND')
place('Device:R', 240, 190, 'R8', '10k', FP_R, {'1': '+3V3', '2': 'ENDSTOP'}, desc='Endstop pull-up')
place('Device:C', 250, 200, 'C4', '100nF', FP_C, {'1': 'ENDSTOP', '2': 'GND'}, desc='Endstop debounce')
place('Connector_Generic:Conn_01x02', 270, 195, 'J8', 'ENDSTOP', FP_XH2, {'1': 'ENDSTOP', '2': 'GND'},
      desc='JST-XH to the rail endstop switch (switch to GND)')

text('Draft generated by Jarvis 13 Dec 2026. Nets are joined by labels; tidy the drawing freely.', 20, 280, 1.5)
text('Motor 48V + 1000uF bulk cap stay OFF this board (PSU -> fuse -> driver direct).', 20, 285, 1.5)

# ---------------- write ----------------
def symbol_sexpr(s):
    out = ['(symbol (lib_id "%s") (at %s %s %d) (unit 1) (exclude_from_sim no) (in_bom %s) (on_board %s) (dnp no) (uuid "%s")'
           % (s['lib_id'], g(s['x']), g(s['y']), s['r'], 'no' if s['power'] else 'yes', 'no' if s['power'] else 'yes', s['uuid'])]
    for i, (k, v, hide) in enumerate(s['props']):
        ox, oy = 0, 0
        m = re.search(r'\(property "%s" "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+)' % k, libsym(s['lib_id'])[0])
        if m and k in ('Reference', 'Value'):
            ox, oy = rot(float(m.group(1)), float(m.group(2)), s['r']); oy = -oy
        if s['power'] and k == 'Value': hide = s['lib_id'] == 'power:PWR_FLAG' and False
        if s['power'] and k == 'Reference': hide = True
        h = ' (hide yes)' if hide else ''
        out.append('  (property "%s" "%s" (at %s %s 0) (effects (font (size 1.27 1.27))%s))' % (k, v, g(s['x']+ox), g(s['y']+oy), h))
    for num in s['pins']:
        out.append('  (pin "%s" (uuid "%s"))' % (num, U()))
    ref = [v for k, v, _ in s['props'] if k == 'Reference'][0]
    out.append('  (instances (project "fuckio-carrier" (path "/%s" (reference "%s") (unit 1))))' % (SCH_UUID, ref))
    out.append(')')
    return '\n'.join(out)

with open(OUT, 'w') as f:
    f.write('(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0")\n')
    f.write('  (uuid "%s")\n  (paper "A3")\n' % SCH_UUID)
    f.write('  (title_block (title "Fuck-io carrier board") (date "2026-12-13") (rev "0.1") (comment 1 "First draft, generated"))\n')
    f.write('  (lib_symbols\n')
    for lib_id in sorted({s['lib_id'] for s in symbols}):
        f.write(libsym(lib_id)[0] + '\n')
    f.write('  )\n')
    for it in items: f.write('  ' + it + '\n')
    for s in symbols: f.write(symbol_sexpr(s) + '\n')
    f.write('  (sheet_instances (path "/" (page "1")))\n  (embedded_fonts no)\n)\n')
print('wrote', OUT, len(symbols), 'symbols', len(items), 'items')

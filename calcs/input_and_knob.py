# Phase 3 input side, UVLO, soft start, knob and short-circuit numbers.
# Hand-calc counterpart: docs/design.md, "Phase 3 component selection".
# Equations and limits: TPS54331 datasheet (SLVS839H) unless a part is named.
RDS_MAX = 0.150      # ohm, high-side switch, max
DCR = 0.028          # ohm, SRP1265A-150M, max
VD = 0.5             # V, MBRS540T3G, max at 5 A
IO = 3.0             # A
D_MAX = 0.9
VIN = 19.0           # V, GST90A19-P1M

# --- Output headroom (Q28) ---
vmax = D_MAX * (VIN - IO * RDS_MAX + VD) - IO * DCR - VD
vin_min = (15.0 + IO * DCR + VD) / D_MAX + IO * RDS_MAX - VD
print(f"Highest VOUT at 3 A from {VIN:.0f} V: {vmax:.2f} V; lowest VIN for 15 V / 3 A: {vin_min:.2f} V")
print(f"Brick range, +/-4 %: {VIN*0.96:.2f} to {VIN*1.04:.2f} V; overvoltage trip up to {VIN*1.35:.2f} V (28 V max VIN)")

# --- UVLO divider on EN (Q20): 1.25 V threshold, 1 uA pull-up, 3 uA hysteresis ---
VEN, I1, IHYS = 1.25, 1e-6, 3e-6
r1 = (15.5 - 14.5) / IHYS
r2 = VEN / ((15.5 - VEN) / 332e3 + I1)
print(f"UVLO for 15.5 V start / 14.5 V stop: R1 {r1/1e3:.0f} kohm, R2 {r2/1e3:.2f} kohm -> 332 k / 28.7 k")
R1, R2 = 332e3, 28.7e3
start = lambda ven: ven + R1 * (ven / R2 - I1)
print(f"  start {start(VEN):.2f} V typ, {start(1.35):.2f} V at EN 1.35 V max; stop {start(VEN) - R1*IHYS:.2f} V typ")
v = VIN * 1.04
ven = (v / R1 + I1 + IHYS) / (1 / R1 + 1 / R2)
print(f"  EN pin at {v:.2f} V in: {ven:.2f} V (6 V abs max)")

# --- Reverse-polarity MOSFET (Q17), AO4485: 15 mohm max, 20 V max gate-source ---
print(f"AO4485: gate-source {v/2:.2f} V at {v:.2f} V in (100k / 100k); loss {IO**2*0.015:.3f} W at 3 A in")

# --- Soft start: 2 uA into C_SS up to 0.8 V ---
for css in (8.2e-9, 22e-9):
    t = 0.8 * css / 2e-6
    print(f"Soft start {css*1e9:.1f} nF: {t*1e3:.2f} ms, {315e-6*15/t:.2f} A to charge 315 uF to 15 V")

# --- Knob (Q3): R6 on top, R7 + pot on the bottom ---
R6, R7 = 7.32e3, 402.0
vo = lambda pot: 0.8 * (1 + R6 / (R7 + pot))
print(f"Knob: {vo(0):.2f} V at 0 ohm, {vo(10e3):.2f} V at 10 kohm, {vo(8e3):.2f} V with a pot 20 % low")
print(f"  open wiper at 15 V: LED carries {(15-1.8)/R6*1e3:.1f} mA and holds VSENSE near 1.8 V (3 V abs max)")

# --- Diode in an output short (Q15), at the 5.8 A typ current limit ---
p = 5.8 * VD
print(f"Diode in a short: {p:.1f} W, needs <= {(150-25)/p:.1f} C/W for a 150 C junction at 25 C ambient")

# --- DCM boundary: load where the inductor current just touches zero ---
print("DCM below: " + ", ".join(
    f"{(vo_+VD)*(1-(vo_+VD)/(VIN+VD))/(15e-6*570e3)/2:.2f} A at {vo_} V" for vo_ in (1.5, 5.0, 12.0, 15.0)))


# --- Plug-in ringing (Q5): brick cord (L, R) into ceramics, with and without the bulk capacitor ---
def peak(l, r, c_bulk, esr, c_cer=10e-6, dt=2e-9):
    i = vc = vb = top = 0.0
    for _ in range(100_000):             # 200 us
        ib = (vc - vb) / esr if c_bulk else 0.0
        i += (VIN - r * i - vc) / l * dt
        vc += (i - ib) / c_cer * dt
        if c_bulk:
            vb += ib / c_bulk * dt
        top = max(top, vc)
    return top


print("Plug-in peak, cord values assumed, 10 uF of ceramics after derating assumed:")
for l in (0.5e-6, 1e-6, 2e-6, 3e-6):
    for r in (0.05, 0.15):
        print(f"  {l*1e6:.1f} uH, {r*1e3:.0f} mohm: ceramics only {peak(l, r, 0, 1):.1f} V, "
              f"with 100 uF / 0.16 ohm {peak(l, r, 100e-6, 0.16):.1f} V")

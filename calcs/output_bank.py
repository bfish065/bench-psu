# Phase 3 output capacitors and compensation (Q7, Q23, Q25).
# Hand-calc counterpart: docs/design.md, "Output capacitors" and "Compensation, redesigned".
# The loop model is the first-order one in loop_check.py: a trend check, not a gate result.
from cmath import phase
from math import pi, degrees

L = 15e-6            # H
V_FLOOR = 1.5        # V, T1 floor (D13)
DI = 1.7             # A, T7 load step, 2 -> 0.3 A
LIMIT = 0.05 * V_FLOOR   # V, T7's 5 %
F = 570e3            # Hz, typ
VIN = 19.0           # V, brick (D27)

# --- Capacitance for the load drop at the floor ---
t_fall = L * DI / V_FLOOR            # inductor current can only fall at VOUT / L
q = DI * t_fall / 2                  # charge pushed into the output caps
print(f"1.5 V load drop, {DI} A: fall time {t_fall*1e6:.1f} us, charge {q*1e6:.2f} uC")
print(f"  C for {LIMIT*1e3:.0f} mV: {q/LIMIT*1e6:.2f} uF; bump with 170 uF: {q/170e-6*1e3:.1f} mV (WEBENCH: 97 mV)")
q_fix = 97e-3 * 170e-6               # charge implied by the WEBENCH result
print(f"  charge implied by WEBENCH {q_fix*1e6:.2f} uC -> C for {LIMIT*1e3:.0f} mV: {q_fix/LIMIT*1e6:.2f} uF effective")

# --- Chosen bank: 1 x 220 uF polymer + 2 x 47 uF ceramic ---
C_POLY, ESR_POLY = 220e-6, 20e-3     # EEH-ZC1V221P, ESR datasheet max
ESR_CER = 3.2e-3                     # per ceramic, as in the simulations
# One ceramic under DC bias. 1.5 V and 15 V read off TDK's curve; 5 V and 12 V interpolated (estimates).
C_CER = {1.5: 47.7e-6, 5.0: 44e-6, 12.0: 36e-6, 15.0: 32.1e-6}
print("Bank at 1.5 V (need the figure above):")
for n in (2, 1):
    c = C_POLY + n * C_CER[1.5]
    print(f"  {n} ceramic(s): typical {c*1e6:.2f} uF, everything 20 % low {0.8*c*1e6:.2f} uF")

# --- RZ from datasheet Eq. 26 at the same design point as D18: 25 kHz at 1.5 V ---
FCO, ROA, GMCOMP, VGGM, VREF = 25e3, 8e6, 12.0, 800.0, 0.8
CO = 252e-6
print(f"RZ (Eq. 26, CO 252 uF): {2*pi*FCO*V_FLOOR*CO*ROA/(GMCOMP*VGGM*VREF):.0f} ohm -> 61.9 kohm")

RZ, CP = 61.9e3, 47e-12
CAPS = lambda v, k=1.0, n=2: [(C_POLY * k, ESR_POLY)] + [(C_CER[v] * k, ESR_CER)] * n


def loop_gain(f, v, cz, caps):
    s = 2j * pi * f
    z_comp = 1 / (1 / ROA + 1 / (RZ + 1 / (s * cz)) + s * CP)
    y_out = 3.0 / v + sum(1 / (r + 1 / (s * c)) for c, r in caps)
    return VREF / v * VGGM / ROA * z_comp * GMCOMP / y_out


def crossover(v, cz, caps):
    lo, hi = 100.0, 1e6
    for _ in range(60):
        mid = (lo * hi) ** 0.5
        if abs(loop_gain(mid, v, cz, caps)) > 1:
            lo = mid
        else:
            hi = mid
    return lo, 180 + degrees(phase(loop_gain(lo, v, cz, caps)))


print("CZ choice: stop at the first standard value with >= 55 deg at 15 V, caps typical and 20 % high")
for cz in (680e-12, 820e-12, 1000e-12, 1200e-12, 1500e-12):
    typ, high = (crossover(15.0, cz, CAPS(15.0, k))[1] for k in (1.0, 1.2))
    print(f"  {cz*1e12:5.0f} pF: {typ:.1f} deg typical, {high:.1f} deg caps high")

TINA = {1.5: (16.78, 60.09), 5.0: (5.81, 68.95), 12.0: (2.88, 61.17), 15.0: (2.47, 58.28)}
print("Loop with RZ 61.9 kohm, CZ 1500 pF, CP 47 pF, 3 A (model | TINA-TI)")
for v in C_CER:
    fc, pm = crossover(v, 1500e-12, CAPS(v))
    print(f"  {v:4.1f} V: {fc/1e3:5.2f} kHz, {pm:.1f} deg | {TINA[v][0]} kHz, {TINA[v][1]} deg")
print("  The model runs high at 1.5 V: it leaves out the power stage's own lag, so don't trust it above ~5 kHz.")

# --- Steady ripple at 3 A, ceramics only (ignores the polymer, so it reads high) ---
for v, c in ((12.0, 2 * C_CER[12.0]), (9.75, 2 * C_CER[12.0])):   # 12 V derating used at 9.75 V too
    di = (VIN - v) * (v / VIN) / (F * L)
    print(f"Ripple at {v} V / 3 A: {di:.4f} A p-p, {(di/(8*F*c) + di*ESR_CER/2)*1e3:.2f} mV p-p (estimate)")

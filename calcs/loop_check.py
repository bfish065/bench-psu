# First-order loop model: a trend check for Q25, not a gate result (WEBENCH decides, D17).
# Same small-signal model behind the datasheet procedure (SLVS839H section 8.2.2.7):
# divider -> error amplifier into RZ + CZ in parallel with CP -> 12 A/V power stage -> COUT || load.
# It leaves out switching delay, slope compensation and large-signal limits, so it reads high above
# about 5 kHz: with the Phase 3 parts at 1.5 V, TINA-TI gives 60 deg where this model gives 88 (D32).
from cmath import phase
from math import pi, degrees

VREF = 0.8          # V
ROA = 8e6           # ohm, error amplifier output resistance
GM_EA = 800 / ROA   # A/V, from VGGM = 800
GMCOMP = 12.0       # A/V, COMP-to-switch-current gain
RZ = 36.5e3         # ohm (D18)
CP = 47e-12         # F (D18)
CO = 170e-6         # F, effective, as in the WEBENCH build
RESR = 0.8e-3       # ohm, combined
IO = 3.0            # A, resistive load


def loop_gain(f, vout, cz):
    s = 2j * pi * f
    z_comp = 1 / (1 / ROA + 1 / (RZ + 1 / (s * cz)) + s * CP)
    z_cap = RESR + 1 / (s * CO)
    r_load = vout / IO
    z_out = r_load * z_cap / (r_load + z_cap)
    return VREF / vout * GM_EA * z_comp * GMCOMP * z_out


def crossover(vout, cz):
    lo, hi = 100.0, 1e6          # gain falls steadily, so bisect for |T| = 1
    for _ in range(60):
        mid = (lo * hi) ** 0.5
        if abs(loop_gain(mid, vout, cz)) > 1:
            lo = mid
        else:
            hi = mid
    return lo, 180 + degrees(phase(loop_gain(lo, vout, cz)))


print("RZ 36.5 kohm, CP 47 pF, CO 170 uF effective, 0.8 mohm, 3 A load")
print("WEBENCH, CZ 680 pF: 12 V 4.3283 kHz / 32.033 deg; 15 V 3.8018 kHz / 30.118 deg")
print("   CZ       VOUT    crossover    phase margin")
for cz in [680e-12, 1.5e-9, 2.2e-9]:
    for vout in [1.5, 5.0, 12.0, 15.0]:
        fc, pm = crossover(vout, cz)
        print(f"{cz * 1e12:5.0f} pF   {vout:4.1f} V   {fc / 1e3:6.2f} kHz   {pm:5.1f} deg")

# Compensation network (Phase 2, step 2.6). Type II network on COMP (pin 6):
# RZ in series with CZ, plus CP in parallel, to GND.
# Procedure and equations: TPS54331 datasheet (SLVS839H) section 8.2.2.7, Eq. 21-28.
# Hand-calc counterpart: docs/design.md, "Compensation (Q4)".
from math import pi, atan, tan, degrees, radians

# Design point (D18): the 1.5 V floor, at the datasheet's maximum crossover
FCO = 25e3          # Hz, crossover target (<= 25 kHz and < 456 kHz / 8)
VO = 1.5            # V, design output (T1 floor, D13)
CO = 150e-6         # F, effective output capacitance used for the design
RESR = 2.5e-3       # ohm, combined ESR of the output bank, assumed
IO = 3.0            # A, full load (T2)
RO = VO / IO        # ohm, load resistance at full load
PM = 70.0           # deg, target phase margin (datasheet example)

# Datasheet constants (section 8.2.2.7)
ROA = 8e6           # ohm, error amplifier output resistance
GMCOMP = 12.0       # A/V, COMP-to-switch-current gain
VGGM = 800.0        # error amplifier DC gain
VREF = 0.8          # V, reference

PL = degrees(atan(2 * pi * FCO * RESR * CO)) - degrees(atan(2 * pi * FCO * RO * CO))  # Eq. 21
PB = PM - 90 - PL                                                                       # Eq. 22
k = tan(radians(PB / 2 + 45))                                                           # Eq. 23
FZ1 = FCO / k                                                                           # Eq. 24
FP1 = FCO * k                                                                           # Eq. 25
RZ = 2 * pi * FCO * VO * CO * ROA / (GMCOMP * VGGM * VREF)                              # Eq. 26
CZ = 1 / (2 * pi * FZ1 * RZ)                                                            # Eq. 27
CP = 1 / (2 * pi * FP1 * RZ)                                                            # Eq. 28

print(f"Design point: VO {VO} V, IO {IO} A, FCO {FCO/1e3:.0f} kHz, CO {CO*1e6:.0f} uF, "
      f"RESR {RESR*1e3:.1f} mohm, PM {PM:.0f} deg")
print(f"  Phase loss PL (Eq. 21):  {PL:.3f} deg")
print(f"  Phase boost PB (Eq. 22): {PB:.3f} deg")
print(f"  k (Eq. 23):              {k:.4f}")
print(f"  FZ1 (Eq. 24):            {FZ1:.1f} Hz")
print(f"  FP1 (Eq. 25):            {FP1:.0f} Hz")
print(f"  RZ (Eq. 26):             {RZ:.2f} ohm")
print(f"  CZ (Eq. 27):             {CZ*1e12:.1f} pF")
print(f"  CP (Eq. 28):             {CP*1e12:.2f} pF")
print("  Standard parts (D18):    RZ 36.5 kohm, CZ 680 pF, CP 47 pF")

# First-order estimate only: with fixed parts, Eq. 26 makes crossover scale with 1/VO.
# WEBENCH Bode results differ (see docs/design.md); this shows the trend, not the value.
print("Crossover with fixed parts, first-order estimate (FCO x 1.5 V / VOUT):")
for V in (1.5, 5.0, 12.0, 15.0):
    print(f"  {V:4.1f} V: {FCO * VO / V / 1e3:.2f} kHz")

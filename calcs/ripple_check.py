# Ripple cross-checks for Phase 2 simulation results.
# Same formulas as output_cap.py: dI = (Vin - Vout) * D / (f * L), dV = dI / (8 f C) + dI * ESR.
# Hand/LTspice/WEBENCH counterparts: docs/design.md, "Phase 2 simulation".
Vin = 19.5   # V
L = 15e-6    # H


def ripple(Vout, f, C, ESR, D=None):
    if D is None:
        D = Vout / Vin   # ideal duty, as in output_cap.py
    dI = (Vin - Vout) * D / (f * L)
    dV = dI / (8 * f * C) + dI * ESR
    return dI, dV


# Step 2.1: LTspice open-loop check, one 47 uF cap, ESR 10 mohm, 570 kHz,
# VOUT as simulated and the duty the simulation was driven with (D 0.27834)
dI, dV = ripple(5.104, 570e3, 47e-6, 0.010, D=0.27834)
print(f"Step 2.1, VOUT 5.104 V, D 0.27834, 570 kHz, 47 uF, ESR 10 mohm: dI {dI:.4f} A p-p, dV {dV*1e3:.3f} mV p-p")

# T3 cross-check for the WEBENCH build: 4 x 42.5 uF effective, 0.8 mohm combined, 570 kHz
dI, dV = ripple(12.0, 570e3, 170e-6, 0.8e-3)
print(f"T3, 12 V / 3 A, 570 kHz, 170 uF eff, ESR 0.8 mohm: dI {dI:.4f} A p-p, dV {dV*1e3:.3f} mV p-p")
dI, dV = ripple(9.75, 570e3, 170e-6, 0.8e-3)
print(f"T3, 9.75 V / 3 A, 570 kHz, 170 uF eff, ESR 0.8 mohm: dI {dI:.4f} A p-p, dV {dV*1e3:.3f} mV p-p")

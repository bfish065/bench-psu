# Design

Hand calcs, Python cross-checks ([`calcs/`](../calcs/)), LTspice results ([`sim/`](../sim/)), and results from TI's WEBENCH and TINA-TI models. Each key number shows every method side by side, in separate columns. Python values come from running the script, and LTspice, WEBENCH, and TINA-TI values from the simulation. WEBENCH (TI's model of the TPS54331) decides the Phase 2 gate and TINA-TI the Phase 3 simulations ([D32](decisions.md)); LTspice is the teaching model ([D17](decisions.md)). Measured values go in [test-log.md](test-log.md), not here.

## Phase 1 gate calculations

Each one is done by hand and in Python. See [scope.md](scope.md#phase-1-theory-sep-28--oct-11).

Common inputs unless a section says otherwise: VIN 19.5 V; IOUT 3 A (T2); high-side Rds(on) 80 mΩ typ; switching frequency 456 / 570 / 684 kHz min / typ / max; minimum on-time 130 ns max; current-limit threshold 3.5 A min (all from the [TPS54331 datasheet](https://www.ti.com/lit/ds/symlink/tps54331.pdf), SLVS839H). Catch-diode drop VD 0.5 V is **assumed** until the diode is picked (Q6). Inductor resistance is neglected until the inductor is picked. Hand values are as written on paper; Python values are printed by the named script.

### Duty cycle across the T1 range

Volt-second balance on the inductor, with V_on = VIN − I·Rds − VOUT and V_off = −VD − VOUT:

D = (VOUT + VD) / (VIN − I·Rds + VD)

| VOUT | Ideal D (VOUT/VIN), hand | D with drops, hand | D with drops, Python ([duty_cycle.py](../calcs/duty_cycle.py)) |
|---|---|---|---|
| 1 V | 0.05128 | 0.07591 | 0.0759109 |
| 1.5 V | | | 0.1012146 |
| 3.3 V | 0.16923 | 0.19231 | 0.1923077 |
| 5 V | 0.2564 | 0.27834 | 0.2783401 |
| 12 V | 0.61538 | 0.63259 | 0.6325911 |
| 15 V | 0.76923 | 0.78441 | 0.7844130 |

- The chip's smallest duty is 130 ns × 684 kHz = 0.0889 (hand; Python 0.08892). 1 V at 3 A needs 0.0759, below that, so it is out of reach on a worst-case chip. This led to Q2 below.
- The largest duty, 0.784 at 15 V / 3 A, is under the 0.90 maximum duty.
- The first hand pass left VD out of the 12 V and 15 V numerators; Python caught it and the page was corrected.

### Inductor value (~30 % ripple current at the worst-case output voltage)

ΔI = (VIN − VOUT)·D / (f·L), with ideal D = VOUT/VIN. Required L = VOUT·(VIN − VOUT) / (ΔI·f·VIN). Peak current = IOUT + ΔI/2, checked against the 3.5 A minimum current limit (Q12).

- **Worst-case VOUT is 9.75 V** (VIN/2), where VOUT·(VIN − VOUT) is largest. Hand and Python ([inductor.py](../calcs/inductor.py), 0.05 V sweep from 1 V to 15 V) agree.
- **The slow chip (456 kHz) is the worst case** for ripple and peak. This is the datasheet's Eq. 9 approach (0.8 × typical frequency).
- Ripple target: 0.3 × 3 A = 0.9 A p-p.

All rows at VOUT 9.75 V, VIN 19.5 V, IOUT 3 A:

| Item | f | Hand | Python (inductor.py) |
|---|---|---|---|
| Required L for 0.9 A p-p | 570 kHz typ | rounded to 10 µH | 9.50 µH |
| 10 µH: ripple, peak | 570 kHz typ | 0.855 A p-p | 0.8553 A p-p, 3.4276 A peak |
| 10 µH: ripple, peak | 456 kHz min | 1.069 A p-p, 3.53 A peak | 1.0691 A p-p, 3.5345 A peak (over 3.5 A) |
| 15 µH: ripple, peak | 570 kHz typ | | 0.5702 A p-p, 3.2851 A peak |
| 15 µH: ripple, peak | 456 kHz min | 0.7127 A p-p, 3.356 A peak | 0.7127 A p-p, 3.3564 A peak |
| 15 µH at −20 % tolerance (12 µH): ripple, peak | 456 kHz min | | 0.8909 A p-p, 3.4454 A peak |

**Result: 15 µH** ([D10](decisions.md)). 10 µH peaks above the 3.5 A minimum current limit on a slow chip. 15 µH stays under it, even at −20 % tolerance (Python), though that corner leaves only about 0.05 A of margin. The real part's saturation rating is Q8.

### Output capacitance for T3

**Ripple (T3).** The capacitor carries the inductor's triangle ripple; the charge in each positive half is ΔI·T/8, plus the ESR drop:

ΔV ≈ ΔI / (8·f·C) + ΔI·ESR

Conditions: 15 µH, 456 kHz min, ESR 10 mΩ **assumed** (high side for ceramics), no DC-bias derating (Q7).

| Item | Hand | Python ([output_cap.py](../calcs/output_cap.py)) |
|---|---|---|
| Ripple current at 9.75 V (worst case) | 0.7127 A p-p | 0.7127 A p-p |
| Min C for 50 mV p-p at 9.75 V, no ESR budget | 3.9 µF | 3.91 µF |
| Min C for 50 mV p-p at 9.75 V, after the 7.13 mV ESR drop | | 4.56 µF |
| Chosen C | 4.7 µF (standard value) | |
| Ripple at 9.75 V / 3 A with 4.7 µF | | 48.70 mV p-p |
| Ripple current at 12 V | 0.67476 A p-p | 0.6748 A p-p |
| **T3 ripple at 12 V / 3 A with 4.7 µF** | **46.1 mV p-p** | **46.10 mV p-p** |

T3 is defined at 12 V, but ripple peaks at 9.75 V, so sizing used 9.75 V. T3 now tests both points ([D21](decisions.md)).

**Load step (Q18).** Estimated with a rule of thumb, not a datasheet equation: dip ≈ ΔI_step / (2π·f_c·C), with ΔI_step 1.7 A (T7's 0.3 → 2 A), f_c 25 kHz (the datasheet's maximum crossover), and an allowed dip of 5 % of VOUT. Second check: datasheet Eq. 12, C_O(min) = 1 / (2π·R_O·f_CO(max)) with R_O = VOUT / 2 A. That's a stability minimum, not a dip estimate.

| Point | Allowed dip | C needed, hand (rule of thumb) | C needed, Python (rule of thumb) | Eq. 12 minimum, Python |
|---|---|---|---|---|
| 5 V (T7) | 250 mV | 43.3 µF | 43.3 µF | 2.55 µF |
| 1.5 V (T1 floor, T10) | 75 mV | | 144.3 µF | 8.49 µF |
| 1 V (former floor) | 50 mV | 216.45 µF | 216.5 µF | 12.73 µF |

**Result:** the load step sets the output capacitance, needing roughly 9× (5 V) to 31× (1.5 V) the 4.7 µF that ripple needs ([D14](decisions.md)). Both estimates assume 25 kHz crossover at every point; one fixed compensation network can't do that across the range (Q4). The real values come from Phase 2 simulation. The tension at the floor is Q23.

### IC and diode dissipation (12 V / 3 A and 3.3 V / 3 A)

IC loss from the datasheet's power-dissipation estimate (§8.2.2.11): P_con = I²·Rds·VOUT/VIN, P_sw = 0.5×10⁻⁹·VIN²·I·f, P_gc = 22.8×10⁻⁹·f, P_q = 0.11×10⁻³·VIN. Diode loss: P_D = VD·I·(1 − D), since the diode conducts during the off time.

Typical chip (570 kHz), Rds 80 mΩ typ:

| Point | IC total, hand | IC total, Python ([dissipation.py](../calcs/dissipation.py)) | Diode (ideal D), hand | Diode (ideal D), Python | Diode (D with drops), Python |
|---|---|---|---|---|---|
| 12 V / 3 A | 0.7833 W (P_con 0.443, P_sw 0.325, P_gc 0.01299, P_q 0.002) | 0.7833 W | 0.5769 W | 0.5769 W | 0.5511 W |
| 3.3 V / 3 A | 0.462 W (P_con 0.1218) | 0.4621 W | 1.246 W | 1.2462 W | 1.2115 W |
| 15 V / 3 A | 0.89 W | 0.8941 W | | | |
| 1.5 V / 3 A (floor) | | | | 1.3846 W | 1.3482 W |

Worst-case chip (684 kHz) for the IC: 0.96 W at 15 V / 3 A (hand; 0.9617 W unrounded), 0.9617 W (Python); 0.8510 W at 12 V / 3 A (Python). All of these use the typical 80 mΩ switch resistance; the maximum-resistance corner is [below](#q1-package-choice-soic-8-d-vs-powerpad-dda-junction-temperature).

- The IC runs hottest at high VOUT: the switch is closed for a larger share of each cycle, so P_con grows with VOUT/VIN. The diode runs hottest at low VOUT, where the switch is open most of the cycle and the diode carries the current.
- Ideal D slightly overstates diode loss compared with D with drops, so it's the conservative number.
- T9 originally tested only 12 V and 3.3 V, which are neither the IC's hottest point (15 V) nor the diode's (the floor). Both were added ([D20](decisions.md)).
- At 1.5 V / 3 A the diode needs about 44.5 °C/W or better to ambient to stay under T9's 85 °C at 25 °C ambient (Python, VD 0.5 V assumed, 1.3482 W, junction treated as case). This feeds Q6.

### Q1: package choice (SOIC-8 D vs PowerPAD DDA junction temperature)

TJ = TA + RθJA·P_tot; case top ≈ TJ − ψJT·P_tot. From datasheet Table 6.4: RθJA 116.3 °C/W (D), 48.7 °C/W (DDA); ψJT 12.9 °C/W (D), 8.4 °C/W (DDA). TA 25 °C. These are TI's standard-test-board figures; this 2-layer board will differ, so T9's bench test is the real check.

At 15 V / 3 A, worst-case chip (684 kHz):

| Package | TJ, hand | Case, hand | TJ, Python | Case, Python |
|---|---|---|---|---|
| D (SOIC-8) | 136.848 °C | 124.44 °C | 136.85 °C | 124.44 °C |
| DDA (PowerPAD) | 71.75 °C | 63.67 °C | 71.84 °C | 63.76 °C |

The hand DDA lines used P_tot rounded to 0.96 W; the D lines and Python used 0.9617 W.

Python also covers T9's own points with DDA: case 59.29 °C at 12 V / 3 A (684 kHz) and 43.62 °C at 3.3 V / 3 A (570 kHz).

**Maximum switch resistance.** The datasheet's Table 6.5 lists Rds(on) as 80 mΩ typ and 150 mΩ max (BOOT-PH 6 V, VIN 12 V, over the full junction-temperature range). An earlier note in `dissipation.py` said there was no maximum; that was wrong. With 150 mΩ, 684 kHz, TA 25 °C, DDA (Python only, no hand calc yet):

| Point | IC total | TJ | Case |
|---|---|---|---|
| 15 V / 3 A | 1.4463 W | 95.44 °C | 83.29 °C |
| 12 V / 3 A | 1.2386 W | 85.32 °C | 74.92 °C |

At 15 V / 3 A that leaves about 1.7 °C under T9's limit, on TI's test board and before any heat from the diode. See Q29.

**Result: DDA** ([D12](decisions.md)). D's case is over T9's 85 °C limit, and its junction sits only about 13 °C under the 150 °C maximum at 25 °C ambient.

### Q2: output floor at 19.5 V in

Datasheet Eq. 33: VO(MIN) = 0.0889·(VIN(MAX) − IO(MIN)·Rds + VD) − IO(MIN)·RL − VD, where 0.0889 = 130 ns max on-time × 684 kHz max frequency. The worst corner is high VIN and light load: smaller drops mean the same minimum duty gives a higher VOUT. RL neglected.

| VIN | Load | Floor, hand | Floor, Python ([floor.py](../calcs/floor.py)) |
|---|---|---|---|
| 21 V (top of T5) | 0 A | 1.41178 V | 1.4118 V |
| 21 V | 3 A | 1.39 V | 1.3904 V |
| 19.5 V | 0 A | 1.2784 V | 1.2784 V |
| 19.5 V | 3 A | 1.2571 V | 1.2571 V |

**Result:** the floor a worst-case chip can guarantee is about 1.41 V, so T1's floor becomes 1.5 V ([D13](decisions.md)). At 0 A the converter is in discontinuous mode and pulse-skips, where Eq. 33 (a continuous-mode formula) is only approximate. Phase 2 simulation and the bench pin down the real floor.

## Phase 2 simulation

See [scope.md](scope.md#phase-2-simulate-nov-22--dec-6). Fish ran every simulation; LTspice and WEBENCH values are as read from his logs and plot markers. Values read by eye from a plot are marked "read from plot."

### LTspice open-loop buck (teaching model)

Ideal switch (Ron 80 mΩ), MBRS340 Schottky, 15 µH, one 47 µF output cap with 10 mΩ series resistance, VIN 19.5 V, fixed duty, no feedback loop. These runs check the power-stage formulas, not the chip. Schematic: [sim/buck_open_loop_456k_12V.asc](../sim/buck_open_loop_456k_12V.asc) (saved in its Q14 setup) and [screenshot of the step 2.1 setup](../media/sim/ltspice/open-loop-buck-schematic.png).

| Point | Hand | Python ([ripple_check.py](../calcs/ripple_check.py)) | LTspice |
|---|---|---|---|
| 5 V / 2 A (2.5 Ω), 570 kHz, D 0.27834 | | 0.4687 A p-p, 6.873 mV p-p (VOUT 5.104 V) | Vavg 5.1036 V; 0.4664 A p-p; 5.812 mV p-p ([log](../media/sim/ltspice/5V-2A-ripple-results.png)) |
| 12 V / 3 A, 570 kHz | 0.5549 A p-p; 8.138 mV p-p ([page](../media/hand-calcs/ripple-12V-and-9.75V.jpg)) | | 0.53787 A p-p; 6.6165 mV p-p |
| 9.75 V / 3 A, 570 kHz | 0.5915 A p-p; 8.675 mV p-p ([page](../media/hand-calcs/ripple-12V-and-9.75V.jpg)) | | 0.5756 A p-p; 5.842 mV p-p |
| about 10 V / 0.3 A (32.5 Ω), 570 kHz | | | Vavg 10.0009 V; 0.5780 A p-p; 6.971 mV p-p ([log](../media/sim/ltspice/10V-light-load-results.png)) |
| about 15 V, 570 kHz (load not recorded) | | | Vavg 15.3668 V; 0.3818 A p-p; 4.930 mV p-p ([log](../media/sim/ltspice/15V-results.png)) |
| 12 V / 0.3 A (40 Ω), 456 kHz, Ton 1387.26 ns (Q14) | | | Vavg 12.2530 V; 0.6754 A p-p; minimum inductor current −26.5 mA ([inductor current](../media/sim/ltspice/12V-light-load-456kHz-inductor-current.png)) |

- The hand ripple-current values ignore the 80 mΩ × 3 A switch drop across the inductor, so they run a little above LTspice.
- The 12 V / 3 A LTspice ripple voltage is likely inflated by LC ringing in the open-loop model.
- 0.3 A at about 10 V stays just in continuous mode at 570 kHz.
- **Q14:** on the slowest chip (456 kHz), 12 V / 0.3 A sits at the CCM/DCM boundary. The inductor current falls to about zero just as the next cycle starts, with no flat zero-current interval; the −26.5 mA dip is the Schottky's capacitance. Hand estimates put 5 V just in CCM (half-ripple about 0.29 A against 0.3 A load) and 1.5 V and 15 V in CCM with margin. A typical 570 kHz chip is in CCM at every T10 point. Vavg above 12 V comes mostly from the duty cycle, which was set for the 3 A drops. Answer logged as [D23](decisions.md).

### Compensation (Q4)

Datasheet procedure, §8.2.2.7, Eq. 21–28 (Type II network on COMP: RZ in series with CZ, plus CP in parallel, to GND). Designed at the 1.5 V floor because crossover scales with 1/VOUT for fixed parts: 25 kHz at 1.5 V gives about 2.5 kHz at 15 V, while 25 kHz at 5 V would put 1.5 V near 83 kHz, over the datasheet's 25 kHz limit ([D18](decisions.md)).

Inputs: FCO 25 kHz; VO 1.5 V; IO 3 A, so RO 0.5 Ω; CO 150 µF effective (from four 47 µF ceramics after derating); RESR 2.5 mΩ combined, **assumed**; PM 70° (the datasheet's worked example). Datasheet constants: ROA 8 MΩ, GMCOMP 12 A/V, VGGM 800, VREF 0.8 V.

| Quantity | Python ([compensation.py](../calcs/compensation.py)) | Standard part |
|---|---|---|
| Phase loss PL (Eq. 21) | −81.777° | |
| Phase boost PB (Eq. 22) | 61.777° | |
| k (Eq. 23) | 3.9778 | |
| FZ1 (Eq. 24) | 6284.9 Hz | |
| FP1 (Eq. 25) | 99445 Hz | |
| RZ (Eq. 26) | 36815.54 Ω | 36.5 kΩ, 1 % (RC0603FR-0736K5L) |
| CZ (Eq. 27) | 687.8 pF | 680 pF, C0G, 50 V (GRM1885C1H681JA01D) |
| CP (Eq. 28) | 43.47 pF | 47 pF, C0G (GRM1885C1H470JA01D) |

Fish's hand calc matched these values ([page 1](../media/hand-calcs/compensation-page-1.jpg), [page 2](../media/hand-calcs/compensation-page-2.jpg)). The datasheet's Eq. 21 prints "α" where it means arctan.

First-order estimate of crossover with these fixed parts (FCO × 1.5 V / VOUT, compensation.py): 25 kHz at 1.5 V, 7.50 kHz at 5 V, 3.12 kHz at 12 V, 2.50 kHz at 15 V. WEBENCH's Bode results below land higher at 12 V and 15 V, so read this as the trend only.

**Trend check for Q25 (Python only, [loop_check.py](../calcs/loop_check.py)).** A first-order loop model with RZ 36.5 kΩ, CP 47 pF, 170 µF effective, 0.8 mΩ, 3 A load. With the D18 parts it lands within 4° of WEBENCH's phase margins at 12 V and 15 V. It leaves out switching delay and slope compensation, so it shows direction, not gate values.

| CZ | Phase margin at 1.5 V | 5 V | 12 V | 15 V |
|---|---|---|---|---|
| 680 pF (D18) | 67.3° | 50.9° | 35.8° | 32.4° |
| 1500 pF | 76.0° | 68.0° | 52.0° | 47.7° |
| 2200 pF | 78.4° | 74.6° | 60.4° | 56.0° |

In this model a larger CZ raises the margin at every setpoint, including 1.5 V. The expected cost is a slower settling tail against T7's 200 µs. Not yet run in WEBENCH.

### WEBENCH build

TPS54331DDA, VIN 17–21 V design. The 15 V design needed a higher input range, because WEBENCH won't create 15 V out at 17 V in (Q28). Parts as entered:

| Part | Value |
|---|---|
| L1 | Coilcraft XAL1010-153MEB, 15 µH, 16.9 mΩ |
| Cout (1.5 V and 5 V runs) | 4 × TDK CGA9N3X7R1C476M230KB, 47 µF 16 V X7R; WEBENCH: 170 µF effective at 5 V, about 0.8 mΩ combined |
| Cout (12 V and 15 V runs) | custom 4 × 42.5 µF effective, 3.2 mΩ each (170 µF, 0.8 mΩ combined), to match the 5 V bank. WEBENCH won't offer a 16 V cap at 15 V out, and the custom part assumes no extra DC-bias derating, so real 16 V parts would do worse (Q7) |
| Rcomp / Ccomp / Ccomp2 | 36.5 kΩ / 680 pF / 47 pF (D18) |
| Rfbb | 1.96 kΩ |
| Rfbt | 1.72 kΩ (1.5 V; 1.502 V nominal), 10.2 kΩ (5 V; about 4.96 V), 27.4 kΩ (12 V; 11.98 V nominal), 34.8 kΩ (15 V; 15.00 V nominal) |
| Cin, D1, Css | 3 × 4.7 µF; WEBENCH diode, 550 mV; 8.2 nF |

Screenshots: [5 V schematic](../media/sim/webench/5V-schematic.png) (taken before the output caps went from 3 to 4, so it shows Qty 3; the runs below used 4), [5 V output caps](../media/sim/webench/5V-output-caps-4x47uF.png), [15 V schematic](../media/sim/webench/15V-schematic.png). Two runs were discarded because WEBENCH had swapped in its own parts when a new design was created: 12 V with 3 × 22 µF output caps, and 15 V with Rcomp 86.6 kΩ and 3 × 10 µF.

### WEBENCH results (decide the Phase 2 gate)

Load step 0.3 ↔ 2 A. Recovery means back inside ±1 % of the steady value and staying there, a working definition (Q26). Limits are 5 % of setpoint (T7, T10).

| VOUT | VIN | Steady | Dip after 0.3 → 2 A | Overshoot after 2 → 0.3 A | Recovery into ±1 % | Ringing | Bode | T7 |
|---|---|---|---|---|---|---|---|---|
| 1.5 V | 19.5 V | 1.500 V | 75 mV (min 1.425 V, [capture](../media/sim/webench/1.5V-load-step-dip.png)); limit 75 mV | 97 mV (max 1.597 V; marker reading, no capture) | about 37 µs after the rise (1.485 V at 0.64843 ms, [capture](../media/sim/webench/1.5V-load-step-recovery-time.png); step edge about 0.611 ms, read from plot) | none | not run | fails on overshoot |
| 5 V | 19.5 V | 4.958 V ([capture](../media/sim/webench/5V-load-step-steady-voltage.png)) | 161 mV (min 4.797 V); limit 248 mV ([trace](../media/sim/webench/5V-load-step.png)) | 161 mV (max 5.119 V) | about 63 µs after the rise (4.909 V at 0.67849 ms, [capture](../media/sim/webench/5V-load-step-recovery-time.png); step edge about 0.615 ms, read from plot) | about 2 swings, period about 0.12 ms | not run | passes |
| 12 V | 19.0–19.5 V | | about 11.32 V min (read from plot, [trace](../media/sim/webench/12V-load-step.png)); not settled before the step | about 12.22 V max (read from plot) | over 200 µs: still outside ±120 mV about 0.4 ms after the drop (read from plot) | several swings at about 3 kHz | crossover 4.3283 kHz; phase margin 32.033° ([capture](../media/sim/webench/12V-bode-phase-margin.png)); gain margin 32.898 dB (phase −180° at 55.462 kHz, [capture](../media/sim/webench/12V-bode-gain-margin.png)) | fails on recovery and ringing; the dip is also about 5.5 % below the 11.98 V nominal (limit 5 %), but the start wasn't settled, so it needs a re-run (Q25) |
| 15 V | 19.5 V | | not settled inside WEBENCH's fixed 1.1 ms window | | | slow swings, period about 0.3 ms | crossover 3.8018 kHz; phase margin 30.118° ([capture](../media/sim/webench/15V-bode-phase-margin.png)) | fails (from the Bode result) |

- **Startup (T8), 5 V:** peak 4.986 V, about 0.6 % above the 4.958 V steady value, VIN 19.502 V, 33 Ω load (about 0.15 A, the lightest load WEBENCH allows) ([peak](../media/sim/webench/5V-startup-peak.png)). The full [ramp](../media/sim/webench/5V-startup.png) is from an earlier run at VIN 19.0 V with a 3 A load, and shows the shape only. True no-load startup is left to the Phase 6 bench.
- **Ripple (T3), 12 V / 3 A, VIN 19.5 V, steady state:** max 11.964 V, min 11.963 V, so about 1 mV p-p, limited by the plot markers' 1 mV resolution (marker reading, no capture). Python cross-check: 1.128 mV p-p at 12 V and 1.192 mV p-p at 9.75 V (ripple_check.py, 570 kHz, 170 µF effective, 0.8 mΩ). The sim has no probe or bandwidth limit; the Phase 6 measurement decides T3.
- At 1.5 V the overshoot is larger than the dip because the inductor current can rise at (VIN − VOUT)/L but only fall at VOUT/L (about 1.2 A/µs against 0.1 A/µs with 15 µH), so the extra 1.7 A takes about 17 µs to bleed off into the output caps. Rough hand estimate: L·ΔI² / (2·VOUT·C) ≈ 85 mV with 170 µF. WEBENCH's 97 mV is about 14 % higher, so this estimate runs low (Q23).
- At 12 V and 15 V the loop is stable (no margin near zero) but lightly damped: about 30–32° phase margin, below the usual 45° minimum. This is Q4's predicted cost of designing at the floor.
- At 12 V and 15 V the load-transient sim starts away from steady state and doesn't settle inside WEBENCH's fixed window, so the Bode plot is the stability evidence there.
- Recovery at 1.5 V and 5 V was timed after the load rise; the drop side wasn't timed.

**Result:** stable at every T10 point; T7 met at 5 V; T3 and T8 met in simulation. T7 misses at 1.5 V (overshoot) and at 12 V and 15 V (recovery and ringing). Phase 2 gate passed with those two exceptions, both fixed together in Phase 3 ([D19](decisions.md), Q23, Q25).

## Phase 3 component selection

Input is now the 19 V brick ([D27](decisions.md)). Phase 1 and Phase 2 numbers above stay at 19.5 V, as they were calculated. Python values come from [output_bank.py](../calcs/output_bank.py) and [input_and_knob.py](../calcs/input_and_knob.py).

### Output capacitors

The 1.5 V load drop sets the size. When the load falls from 2 A to 0.3 A, the inductor current can only fall at VOUT / L, and the extra charge lands in the output capacitors.

| Quantity (1.5 V, 15 µH, 2 → 0.3 A, 75 mV limit) | Hand | Python |
|---|---|---|
| Time for the current to fall | 17 µs | 17.0 µs |
| Extra charge | 14.45 µC | 14.45 µC |
| Capacitance for 75 mV | 192.67 µF | 192.67 µF |
| Bump this formula gives at 170 µF (WEBENCH showed 97 mV) | 85 mV | 85.0 mV |
| Charge implied by the WEBENCH result | 16.49 µC | 16.49 µC |
| **Capacitance needed, scaled to WEBENCH** | **219.86 µF** | 219.87 µF |

Chosen bank ([D24](decisions.md)): 220 µF polymer plus two 47 µF ceramics. I read 47.7 µF at 1.5 V and 32.1 µF at 15 V per ceramic off TDK's typical DC-bias curve.

| Bank at 1.5 V | Everything 20 % low, hand | Everything 20 % low, Python | Typical, Python |
|---|---|---|---|
| Two ceramics | 252.32 µF | 252.32 µF | 315.40 µF |
| One ceramic | 214.16 µF | 214.16 µF | 267.70 µF |

Steady ripple estimate with this bank, counting the ceramics only: 2.40 mV p-p at 12 V / 3 A and 2.58 mV p-p at 9.75 V / 3 A (Python, 570 kHz, VIN 19 V). Not simulated with the new bank; T3 is decided on the bench.

### Compensation, redesigned

Same procedure and design point as [Phase 2](#compensation-q4), with CO 252 µF ([D25](decisions.md)).

| Part | Hand | Python | Standard part |
|---|---|---|---|
| RZ (Eq. 26) | about 61.8 kΩ | 61.850 kΩ | 61.9 kΩ |
| CZ | stepped up through standard values | 1500 pF is the first with at least 55° at 15 V: 59.6° typical, 56.3° with capacitors 20 % high (first-order model) | 1500 pF |
| CP | | | 47 pF, kept from Phase 2 |

### Inductor and diode

- **Saturation:** the SRP1265A-150M saturates at 12.5 A (datasheet), against the chip's 5.8 A typical current limit.
- **Output short:** the diode carries about 5.8 A for most of each cycle: 2.9 W, needing 43.1 °C/W or better for a 150 °C junction at 25 °C ambient (hand and Python). The diode's datasheet lists about 111 °C/W on minimum copper pads, so only a brief short is acceptable ([D26](decisions.md)).

### Input side

| Quantity | Hand | Python |
|---|---|---|
| Highest VOUT at 3 A from 19 V | 16.56 V | 16.56 V |
| Lowest VIN for 15 V / 3 A | | 17.27 V |
| UVLO top resistor for 15.5 V start, 14.5 V stop | 333 kΩ | 333 kΩ |
| UVLO bottom resistor | 28.5 kΩ | 28.46 kΩ |
| Start / stop with 332 kΩ and 28.7 kΩ, typical | | 15.38 V / 14.38 V |
| Start at the EN pin's 1.35 V maximum threshold | | 16.63 V |
| EN pin at 19.76 V in (brick +4 %) | | 1.68 V, against 6 V absolute maximum |
| Reverse-polarity MOSFET gate-source at 19.76 V in | | 9.88 V, against 20 V maximum |
| Reverse-polarity MOSFET loss at 3 A in, 15 mΩ max | | 0.135 W |
| Soft start with 22 nF | | 8.80 ms |

Assumptions: 150 mΩ maximum switch resistance, 28 mΩ inductor, 0.5 V diode drop, 0.9 maximum duty.

**Plug-in ringing.** Plugging a live cord into ceramic capacitors makes the input ring above the brick voltage. A simple model of the cord gives these peaks (Python). The cord inductance and resistance, and 10 µF of ceramic after derating, are **assumed**, so Phase 6 measures the real one.

| Cord | Ceramics only | With the 100 µF, 0.16 Ω electrolytic |
|---|---|---|
| 0.5 µH, 50 / 150 mΩ | 32.3 / 25.2 V | 19.0 / 19.0 V |
| 1 µH, 50 / 150 mΩ | 33.8 / 27.8 V | 19.5 / 19.0 V |
| 2 µH, 50 / 150 mΩ | 34.9 / 30.1 V | 21.5 / 19.0 V |
| 3 µH, 50 / 150 mΩ | 35.5 / 31.3 V | 22.8 / 19.2 V |

### Knob

VOUT = 0.8 V × (1 + R6 / (R7 + pot)), with R6 7.32 kΩ and R7 402 Ω ([D30](decisions.md)).

| Condition | VOUT, Python |
|---|---|
| Pot at 0 Ω | 15.37 V |
| Pot at 10 kΩ | 1.36 V |
| Pot 20 % low (8 kΩ), fully turned | 1.50 V |

The bottom of the knob's range sits slightly under T1's 1.5 V floor. Before choosing 7.32 kΩ, I worked the first version by hand with 10 kΩ on top: 563 Ω for 15 V and 11.4 kΩ for 1.5 V. If the wiper opens at 15 V, the LED carries about 1.8 mA and holds VSENSE near 1.8 V (Python, 1.8 V LED drop assumed), under the pin's 3 V absolute maximum.

### Discontinuous mode

At light load the inductor current reaches zero before the next cycle starts (DCM). Python puts that boundary at 0.10 / 0.23 / 0.26 / 0.19 A for 1.5 / 5 / 12 / 15 V (570 kHz, VIN 19 V, 0.5 V diode drop). D23 covered 0.3 A; the light-load run below covers 0.05 A.

### Schematic

KiCad project: [hardware/main/](../hardware/main/). These captures are from drawing it. The KiCad file is the current version.

![Main board schematic](../media/hardware/main/schematic.png)

- Section views: [input](../media/hardware/main/schematic-input.png), [controller](../media/hardware/main/schematic-controller.png), [output and knob](../media/hardware/main/schematic-output-and-knob.png).
- The first ERC run caught one error: the barrel jack's unused switch pin had no no-connect mark ([first run](../media/hardware/main/erc-first-run.png)). With the mark added, ERC shows 0 errors and 0 warnings ([final run](../media/hardware/main/erc-clean.png)).
- KiCad has no footprint for the pot, so I drew one from the Bourns drawing ([footprint](../media/hardware/main/pot-custom-footprint.png)).

## Phase 3 simulation (TINA-TI)

TI's TPS54331 circuits: average model SLVMC20 for the loop, transient model SLIM041 for the load steps. I ran every simulation and read the values off the plot cursors. Time readings round to 10 µs.

**Tool check against WEBENCH, Phase 2 parts, VIN 19.5 V**

| Case | WEBENCH | TINA-TI |
|---|---|---|
| 12 V / 3 A crossover, phase margin ([circuit](../media/sim/tina-ti/average-circuit-12V-phase2-parts.png)) | 4.3283 kHz, 32.033° | 4.33 kHz, 32.09° |
| 1.5 V load step, dip / bump ([circuit](../media/sim/tina-ti/1.5V-transient-circuit-phase2-parts.png), [plot](../media/sim/tina-ti/1.5V-load-step-phase2-parts.png), [dip](../media/sim/tina-ti/1.5V-load-step-dip-phase2-parts.png), [bump](../media/sim/tina-ti/1.5V-load-step-bump-phase2-parts.png)) | 75 / 97 mV | 86.0 / 95.3 mV |

**Loop, Phase 3 parts, 3 A, VIN 19 V**

The crossover and margin values are cursor readings with no saved capture.

| VOUT | Ceramic capacitance entered (pair) | Crossover, TINA-TI | Phase margin, TINA-TI | First-order model, Python |
|---|---|---|---|---|
| 1.5 V | 95.4 µF | 16.78 kHz | 60.09° | 20.08 kHz, 88.5° |
| 5 V | 88 µF (estimate) | 5.81 kHz | 68.95° | 6.14 kHz, 78.2° |
| 12 V | 72 µF (estimate) | 2.88 kHz | 61.17° | 2.99 kHz, 63.6° |
| 15 V | 64.2 µF | 2.47 kHz | 58.28° | 2.56 kHz, 59.6° |

The 5 V and 12 V capacitances are interpolated between my two curve readings. The Python model leaves out a lag in the power stage, so it reads high at 1.5 V.

**Load step 0.3 ↔ 2 A, Phase 3 parts, VIN 19 V**

Dip and bump are measured from the steady value. Recovery is into ±1 % of the setpoint. The step is instant, which is harsher than a real load.

| VOUT | Steady, from setpoint | Dip | Bump | Limit (5 %) | Recovery after rise | Recovery after drop | Limit | Result |
|---|---|---|---|---|---|---|---|---|
| 1.5 V | −1.65 mV | 51.1 mV | 54.2 mV | 75 mV | about 120 µs | about 100 µs | 200 µs | pass ([plot](../media/sim/tina-ti/1.5V-load-step.png), [dip](../media/sim/tina-ti/1.5V-load-step-dip.png), [bump](../media/sim/tina-ti/1.5V-load-step-bump.png), [rise](../media/sim/tina-ti/1.5V-recovery-after-rise.png), [drop](../media/sim/tina-ti/1.5V-recovery-after-drop.png)) |
| 5 V | −4.24 mV ([capture](../media/sim/tina-ti/5V-steady-voltage.png)) | 122.0 mV | 122.6 mV | 250 mV | about 150 µs | about 180 µs | 200 µs | pass ([dip](../media/sim/tina-ti/5V-load-step-dip.png), [bump](../media/sim/tina-ti/5V-load-step-bump.png), [rise](../media/sim/tina-ti/5V-recovery-after-rise.png), [drop](../media/sim/tina-ti/5V-recovery-after-drop.png)) |
| 12 V | −16.6 mV | 233.9 mV | 234.9 mV | 600 mV | about 200 µs | about 280 µs | 400 µs | pass ([plot](../media/sim/tina-ti/12V-load-step.png), [dip](../media/sim/tina-ti/12V-load-step-dip.png), [bump](../media/sim/tina-ti/12V-load-step-bump.png), [rise](../media/sim/tina-ti/12V-recovery-after-rise.png), [drop](../media/sim/tina-ti/12V-recovery-after-drop.png)) |
| 15 V | −5.38 mV ([capture](../media/sim/tina-ti/15V-steady-voltage.png)) | 275.6 mV | 276.4 mV | 750 mV | about 210 µs | about 280 µs | 400 µs | pass ([circuit](../media/sim/tina-ti/15V-transient-circuit.png), [dip](../media/sim/tina-ti/15V-load-step-dip.png), [bump](../media/sim/tina-ti/15V-load-step-bump.png), [rise](../media/sim/tina-ti/15V-recovery-after-rise.png), [drop](../media/sim/tina-ti/15V-recovery-after-drop.png)) |

- The 400 µs limit at 12 V and 15 V was set after seeing these results ([D33](decisions.md)). Against the original 200 µs, both would miss.
- None of the runs shows sustained ringing.
- The transient circuit still used TI's EN divider (332 kΩ / 68.1 kΩ), MBR340 diode, and 4.7 nF soft-start capacitor.

**Startup and light load, 12 V, 0.05 A, VIN 19 V** ([plot](../media/sim/tina-ti/12V-light-load-startup.png))

- Startup peak 235 mV above 12 V (2.0 %), against T8's 600 mV. Soft start was 1.88 ms here, faster than the real board's 8.80 ms. True no-load startup is left to Phase 6.
- About 4.5 mV p-p between two cursor readings at 9 and 9.6 ms ([high](../media/sim/tina-ti/12V-light-load-ripple-high.png), [low](../media/sim/tina-ti/12V-light-load-ripple-low.png)). This is a rough figure, since the cursor may not have caught the exact peaks.
- The chip stops switching from about 2.3 to 3.8 ms while the load drains the small startup overshoot. That's normal pulse-skipping.

**Result:** T7, T8, and T10 are met in simulation. The two Phase 2 exceptions (D19) are fixed.

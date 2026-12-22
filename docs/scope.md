# Scope: adjustable bench power supply (TPS54331 buck)

*Status: Phase 2 gate passed 2026-12-04 with two logged exceptions (D19); next: practice board, then Phase 3 · Last updated 2026-12-22*

## Goal

Design, lay out, build, and characterize a single-channel adjustable bench supply: a non-synchronous buck converter on a custom 2-layer PCB, fed by a 19–20 V laptop brick. Done means a working supply plus a measured-vs-target record solid enough to defend line by line.

Two principles run through every phase:

- **Three-way agreement.** Every key number is worked out three ways (hand calc, Python in `calcs/`, LTspice in `sim/`) before hardware exists, then checked against measurement.
- **Rev 2 is planned.** First boards usually have a mistake. Finding it, fixing it, and writing down how is part of the project.

## Architecture

- **Input:** 19–20 V barrel-jack laptop brick, ≥ 65 W. Deliberately not mains.
- **Controller:** TI TPS54331: 3.5–28 V in, 3 A out, fixed 570 kHz, integrated 80 mΩ high-side MOSFET, current-mode control with external compensation, 0.8 V reference, pulse-skipping Eco-mode at light load.
- **Power stage:** external Schottky catch diode (non-synchronous), inductor, ceramic output capacitors.
- **Adjustment:** feedback-divider pot mounted on the PCB with its shaft through the panel. The feedback node is high-impedance and noise-sensitive, so no wires out to a panel pot.
- **Built-in protection:** cycle-by-cycle current limit, frequency foldback, thermal shutdown, overvoltage transient protection, programmable input UVLO.

## Target spec

IDs match rows in the values ledger ([test-log.md](test-log.md)).

| ID | Quantity | Target | Conditions |
|---|---|---|---|
| T1 | Output range | 1.5 V to 15 V (floor from D13) | VIN 19.5 V |
| T2 | Output current | 3 A continuous | across T1, within T9 |
| T3 | Output ripple | < 50 mV p-p (reason: D22) | 12 V / 3 A and 9.75 V / 3 A (D21); 20 MHz BW limit; ground-spring probe at the output cap |
| T4 | Load regulation | ΔVOUT (DC mean) ≤ 2 % of setpoint | 0.3 → 3 A, at 5 V and 12 V |
| T5 | Line regulation | ΔVOUT (DC mean) ≤ 1 % of setpoint | VIN 17 → 21 V from a bench supply; 12 V / 1.5 A |
| T6 | Efficiency | > 85 % | 12 V / 1.5 A; also log 0.5, 1, 2, 3 A |
| T7 | Load-step response | peak deviation ≤ 5 %, recovery ≤ 200 µs, no sustained ringing | 0.3 → 2 A step at 5 V |
| T8 | Startup overshoot | peak ≤ 5 % above setpoint | power-up into no load |
| T9 | Thermal | every part < 85 °C case | 10 min each at 12 V / 3 A, 3.3 V / 3 A, 1.5 V / 3 A, and 15 V / 3 A (D20); room ambient |
| T10 | Stability across range | T7 criteria met | at the output floor, 5 V, 12 V, 15 V |

## Phases and gates

A phase is done when its gate passes, with the numbers recorded in `design.md` or the ledger. Dates assume about 3–4 hours a week. Phases 2–6 were rescheduled on 2026-11-21 (D16) after Phase 1 ran about six weeks long.

### Phase 0: Setup (Sep 22 – 27)

Repo, seed files, Claude Code scaffold, claude.ai Project.

**Gate:** repo scaffolded and pushed; Project reads it.

### Phase 1: Theory (Sep 28 – Oct 11)

- Read: the TPS54331 datasheet's application section; TI SLVA477, *Basic Calculation of a Buck Converter's Power Stage*; TI SLVA057, *Understanding Buck Power Stages in Switchmode Power Supplies*.
- Watch: Phil's Lab and GreatScott! buck-converter videos.
- Sort out lab access (Q11).

**Gate** (each done by hand and in Python):

- duty cycle across the T1 range
- inductor value for ~30 % ripple current at the worst-case output voltage (work out which one that is)
- output capacitance for T3
- IC and diode dissipation at 12 V / 3 A and at 3.3 V / 3 A
- answers to Q1 and Q2

**Gate passed 2026-11-21.** Results in [design.md](design.md#phase-1-gate-calculations); decisions D10–D15.

### Phase 2: Simulate (Nov 22 – Dec 6)

- Build an ideal-switch buck in LTspice. LTspice ships Analog Devices models, not TI's, so the generic model is the teaching tool.
- Then check the part-specific design in TI WEBENCH Power Designer or PSpice for TI.
- Compensation: follow the datasheet procedure (Q4, answered in D19).
- Do the practice board alongside it (below).

**Gate:** clean startup (T8); ripple under T3; load step meets T7 at 5 V; stable at every T10 point.

**Gate passed 2026-12-04** with two logged exceptions: T7 overshoot at 1.5 V, and T7 recovery and ringing at 12 V and 15 V (about 30–32° phase margin). Both are fixed in Phase 3. Results in [design.md](design.md#phase-2-simulation); decisions D17–D23.

### Practice board (was due Dec 6; new date is Q30)

Push a trivial board, such as a TPS54331 breakout, all the way through KiCad → JLCPCB. About two hours of work. It catches footprint, silkscreen, and ordering mistakes on a board you don't care about.

**Gate:** it arrives, and real parts fit its footprints.

### Finals pause (about Dec 7 – 18)

No project work planned. Exact dates are Q24.

### Phase 3: Schematic + BOM (Dec 19 – 31, winter break)

- KiCad schematic from the Phase 1–2 values.
- Resolve Q3, Q5–Q8, Q10, Q15–Q17, Q20, and Q26–Q29 before finalizing the BOM.
- Resize the output capacitors (Q7, Q23) and redesign the compensation for 12–15 V (Q25), then re-simulate all four T10 points in WEBENCH (D19).
- Sanity-check against a WEBENCH auto-design *after* doing your own.

**Gate:** ERC clean; every part in stock at Digi-Key; BOM for three builds within budget.

### Phase 4: Layout (Jan 1 – 14, 2027)

Reproduce the datasheet's layout example faithfully; don't invent.

- Read TI's *Five steps to a great PCB layout for a step-down converter* first.
- Keep the hot loop (input cap → high-side switch → diode) tight; solid ground pour; feedback trace and pot far from the switch node.

**Gate:** DRC clean; one outside review (r/PrintedCircuitBoard) addressed. **Order boards and parts by Thu Jan 14, 2027.**

### Phase 5: Order + assemble (about Jan 25 – Feb 7, 2027, once boards arrive)

- JLCPCB with expedited shipping; check import fees at checkout. Parts for three builds from Digi-Key, because something will smoke.
- Build unit 1 alone first.

**Gate:** unit 1 assembled; no short from VIN or VOUT to GND.

### Phase 6: Bring-up + characterize (Feb 8 – 28, 2027)

- First power-up from a current-limited bench supply set low, no load. The brick comes after.
- Measure every T-row; save ripple and load-step captures to `media/`.

**Gate:** ledger complete for T1–T10, each pass/fail with board ID; README results filled in.

### Stretch (after Phase 6)

Enclosure (3D-printed), banana jacks, panel meter. Or v2 with adjustable current limiting, making it a true CC/CV supply. Rev 2 of the board if rev 1 needs fixes.

## Open questions

Each answer becomes an entry in [decisions.md](decisions.md). Q4, Q13, Q14, Q19, Q21, and Q22 were answered at the Phase 2 gate (D17–D23).

| # | Question | By | Notes |
|---|---|---|---|
| Q3 | Pot wiring that fails *low* | Phase 3 | If the pot sits in the divider's top leg and its wiper opens, VSENSE drops to 0 V and the controller drives the output toward VIN, putting up to ~19 V into whatever's connected. The IC's overvoltage protection won't catch it. Wire it so an open wiper drives the output down. Datasheet: VSENSE absolute maximum is 3 V, so the fail-low wiring must never leave VSENSE connected only to VOUT (up to 15 V) through the top resistor. |
| Q5 | Input hot-plug protection | Phase 3 | Plugging a brick into ceramic-only input caps can ring to ~2× VIN, past the IC's 30 V absolute-maximum VIN (datasheet; 28 V is the recommended maximum). Add a bulk electrolytic for damping; consider a TVS. A TVS whose standoff clears the highest brick voltage typically clamps well above 30 V, so check its clamping voltage against 30 V; the electrolytic likely does most of the work. See LT AN88. |
| Q6 | Catch-diode package | Phase 3 | Worst-case diode loss is at low VOUT and 3 A, where it conducts most of each cycle: ~1.2–1.4 W. SMA packages run too hot there; look at SMB/SMC. At 1.5 V / 3 A it needs about 44.5 °C/W or better to ambient to stay under T9's 85 °C (Python, 25 °C ambient, VD 0.5 V assumed). Rate it ≥ 40 V and ≥ 3 A. |
| Q7 | Output capacitors | Phase 3 | Ceramic capacitors lose a large share of their capacitance under DC bias. At 15 V out, use 35–50 V parts and check the derated value on the manufacturer's curve. |
| Q8 | Inductor saturation | Phase 3 | Saturation current must cover the IC's current limit, not just 3 A plus ripple. Datasheet: current-limit threshold 3.5 A min, 5.8 A typ at VIN 12 V; no maximum is given, so the rating needs margin above 5.8 A. How much? |
| Q9 | Test load for 3 A | Phase 5 | Lab electronic load, power resistors (15 V / 3 A is 45 W), or a cheap DC load module? |
| Q10 | Brick and connector | Phase 3 | Which brick (≥ 65 W; 15 V × 3 A is 45 W out), and which barrel size; the PCB jack must match. |
| Q15 | Sustained output short or overload | Phase 3 | Bench supplies get shorted and overloaded. Nothing enforces T2's 3 A: the current-limit threshold is 3.5 A min, 5.8 A typ, no maximum given (datasheet, VIN 12 V), so a load can draw well above 3 A. The datasheet describes cycle-by-cycle limiting and frequency foldback but no hiccup mode, and thermal shutdown protects the IC, not the catch diode or inductor. In a short the diode carries the limit current for most of each cycle. Can the diode and inductor survive sustained overload, and is that a requirement? |
| Q16 | Back-feed from the output | Phase 3 | With a battery or another supply on the output and the brick unplugged, current flows backward through the high-side MOSFET's body diode into VIN. Protect against it? |
| Q17 | Input reverse polarity | Phase 3 | A wrong-polarity barrel plug. Add reverse-polarity protection, and at what cost in efficiency (T6)? |
| Q20 | Input UVLO thresholds | Phase 3 | The datasheet recommends an external UVLO divider on EN unless VIN stays more than 2 V above VOUT. Pick start and stop voltages for a 19–20 V brick with up to 15 V out. |
| Q23 | Load-step capacitance at the output floor | Phase 3 | T7's 5 % at the 1.5 V floor allows 75 mV. WEBENCH with about 170 µF effective gave a 75 mV dip and a 97 mV load-drop overshoot (D19). The overshoot is set by the slow VOUT/L fall of inductor current at low VOUT; rough hand estimate L·ΔI² / (2·VOUT·C) needs about 193 µF effective for 75 mV with 15 µH. That formula gave 85 mV where WEBENCH gave 97 mV, so scaling by 97/85 puts the need nearer 220 µF effective (rough estimate; confirm in WEBENCH). Options: more ceramics (about 6 × 47 µF before derating), a bulk polymer cap, or relaxing T10 at the floor (a target change). A smaller inductor helps but raises peak current toward the 3.5 A minimum current limit (D10). Decide together with Q7 and Q25. |
| Q25 | Compensation that meets T7 at 12–15 V | Phase 3 | With D18's parts, WEBENCH gives 32.033° phase margin at 12 V (crossover 4.3283 kHz) and 30.118° at 15 V (3.8018 kHz); the load step rings and recovers in more than 200 µs. The 12 V dip also looks over T7's 5 % (about 11.32 V min against 11.98 V nominal, about 5.5 %, read from plot), but that run started unsettled, so re-run it. One idea: place CZ's zero lower with a larger CZ. A first-order model (`calcs/loop_check.py`) shows more phase margin at every setpoint, including 1.5 V, for 1500–2200 pF; the expected cost is slower recovery. Not yet checked in WEBENCH. Any new output capacitance (Q23) changes Eq. 26, so redesign after the caps are picked. |
| Q26 | What does T7's "recovery" mean? | Phase 3 | T7 gives ≤ 200 µs but no band. Phase 2 used a working definition: back inside ±1 % of the steady value and staying there (±15 mV at 1.5 V, ±50 mV at 5 V, ±120 mV at 12 V). Confirm or change, and say whether it's timed after the load rise, the drop, or both (Phase 2 timed 1.5 V and 5 V after the rise only). |
| Q27 | Why are T7's limits 5 % and 200 µs? | Phase 3 | Like T3 before D22, T7's peak-deviation and recovery limits have no recorded reason. Log one, or change them, while Q23 and Q25 are being solved. |
| Q28 | Minimum VIN for 15 V out | Phase 3 | WEBENCH refuses a 15 V / 3 A design at VIN 17–21 V; 15 V out needs a duty cycle close to the 0.90 maximum once switch and diode drops are counted. T1 is stated at VIN 19.5 V and T5 tests VIN 17 → 21 V at 12 V, so 15 V at low VIN isn't required, but the brick's sag under load and the UVLO choice (Q20) should leave enough headroom. Work out the minimum VIN for 15 V / 3 A (datasheet Eq. 32) and state it in T1. |
| Q29 | Thermal margin at maximum switch resistance | Phase 3 | The datasheet's maximum Rds(on) is 150 mΩ (typ 80 mΩ). At 15 V / 3 A, 684 kHz, 25 °C ambient, the DDA case estimate rises from 63.76 °C to 83.29 °C (Python), against T9's 85 °C, on TI's test board and before heat from the diode. How much copper and how many thermal vias does the layout need, and is the margin enough? |
| Q30 | New practice-board order date | Now | The Dec 6 date (D16) passed with the schematic done and layout not started. Pick a new date that still lets the board teach something before the main board is ordered on Jan 14. PCB makers also close around Chinese New Year in early February 2027, so a late main-board order risks a longer wait. |
| Q24 | Exact finals and winter-break dates; internship application deadlines | Overdue (was Phase 2) | The D16 schedule assumes finals about Dec 7 – 18 and break from Dec 19. Application deadlines decide when README results need to be in. |

## Measurement notes

- **Ripple:** 20 MHz bandwidth limit, ground-spring (tip-and-barrel) probing right at the output capacitor. A long ground lead picks up switching spikes that aren't really there.
- **Light load:** below ~160 mA peak inductor current the chip enters Eco-mode and skips pulses. Bursty ripple there is normal, not instability.
- **Efficiency:** measure VIN, IIN, VOUT, and IOUT at the board terminals, not from the supply's front panel.
- **Every value:** statistic, conditions, board ID, date.

## Budget (estimates; verify at checkout)

| Item | Est. |
|---|---|
| PCBs: practice + main, with expedited shipping and any import fees | $30–60 |
| Parts for three builds (Digi-Key) | ~$40 |
| Laptop brick, 19–20 V, ≥ 65 W (used or generic) | $15–25 |
| Pot, knob, jacks, standoffs | ~$15 |
| Test load, if the lab can't lend one (Q9) | $0–40 |
| Soldering iron (e.g., Pinecil), optional | $0–40 |
| **Total** | **~$100–220** |

## Resources

- [TPS54331 datasheet](https://www.ti.com/lit/ds/symlink/tps54331.pdf): application section, compensation procedure, layout example, thermal data
- TI SLVA477, *Basic Calculation of a Buck Converter's Power Stage*
- TI SLVA057, *Understanding Buck Power Stages in Switchmode Power Supplies*
- TI Analog Applications Journal, *Five steps to a great PCB layout for a step-down converter*
- Linear Technology AN88, *Ceramic Input Capacitors Can Cause Overvoltage Transients*
- Phil's Lab (YouTube): KiCad and buck-converter design
- GreatScott! (YouTube): buck-converter basics
- Tools: KiCad, LTspice, TI WEBENCH Power Designer, PSpice for TI, JLCPCB, Digi-Key

## Decisions

All decisions are logged in [decisions.md](decisions.md).

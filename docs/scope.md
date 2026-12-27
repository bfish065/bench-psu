# Scope: adjustable bench power supply (TPS54331 buck)

*Status: Phase 3 gate passed 2026-12-27 (D38); next: Phase 4 layout · Last updated 2026-12-27*

## Goal

Design, lay out, build, and characterize a single-channel adjustable bench supply: a non-synchronous buck converter on a custom 2-layer PCB, fed by a 19 V laptop-style brick. Done means a working supply plus a measured-vs-target record solid enough to defend line by line.

Two principles run through every phase:

- **Three-way agreement.** Every key number is worked out three ways (hand calc, Python in `calcs/`, LTspice in `sim/`) before hardware exists, then checked against measurement.
- **Rev 2 is planned.** First boards usually have a mistake. Finding it, fixing it, and writing down how is part of the project.

## Architecture

- **Input:** Mean Well GST90A19-P1M brick, 19 V, 90 W, through a 5.5 × 2.5 mm barrel jack (D27). Deliberately not mains. A P-channel MOSFET blocks reverse polarity (D28), and a 100 µF electrolytic damps plug-in ringing.
- **Controller:** TI TPS54331: 3.5–28 V in, 3 A out, fixed 570 kHz, integrated 80 mΩ high-side MOSFET, current-mode control with external compensation, 0.8 V reference, pulse-skipping Eco-mode at light load.
- **Power stage:** 15 µH inductor and external Schottky catch diode (D26); one polymer and two ceramic output capacitors (D24).
- **Adjustment:** feedback-divider pot mounted on the PCB with its shaft through the panel. The feedback node is high-impedance and noise-sensitive, so no wires out to a panel pot. Wired so an open wiper drops the output (D30).
- **Built-in protection:** cycle-by-cycle current limit, frequency foldback, thermal shutdown, overvoltage transient protection, input UVLO set to start near 15.4 V (D29). A brief output short is survivable; a sustained one isn't (D26).

## Target spec

IDs match rows in the values ledger ([test-log.md](test-log.md)).

| ID | Quantity | Target | Conditions |
|---|---|---|---|
| T1 | Output range | 1.5 V to 15 V (floor from D13) | VIN 19 V (D27); 15 V / 3 A needs VIN of about 17.3 V or more (D29) |
| T2 | Output current | 3 A continuous | across T1, within T9 |
| T3 | Output ripple | < 50 mV p-p (reason: D22) | 12 V / 3 A and 9.75 V / 3 A (D21); 20 MHz BW limit; ground-spring probe at the output cap |
| T4 | Load regulation | ΔVOUT (DC mean) ≤ 2 % of setpoint | 0.3 → 3 A, at 5 V and 12 V |
| T5 | Line regulation | ΔVOUT (DC mean) ≤ 1 % of setpoint | VIN 17 → 21 V from a bench supply; 12 V / 1.5 A |
| T6 | Efficiency | > 85 % | 12 V / 1.5 A; also log 0.5, 1, 2, 3 A |
| T7 | Load-step response | peak deviation ≤ 5 %, recovery ≤ 200 µs, no sustained ringing (D33) | 0.3 ↔ 2 A step at 5 V; recovery is into ±1 % of the setpoint, after both the rise and the drop |
| T8 | Startup overshoot | peak ≤ 5 % above setpoint | power-up into no load |
| T9 | Thermal | every part < 85 °C case | 10 min each at 12 V / 3 A, 3.3 V / 3 A, 1.5 V / 3 A, and 15 V / 3 A (D20); room ambient |
| T10 | Stability across range | T7 criteria met, with recovery ≤ 400 µs at 12 V and 15 V (D33) | at the output floor, 5 V, 12 V, 15 V |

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
- Resolve the open questions that affect parts before finalizing the BOM (answered in D24–D33).
- Resize the output capacitors and redesign the compensation for 12–15 V, then re-simulate all four T10 points (D24, D25, D32).
- Sanity-check against a WEBENCH auto-design *after* doing your own.

**Gate:** ERC clean; every part in stock at Digi-Key; BOM for two builds (D34) within budget.

**Gate passed 2026-12-27** (D38). The simulations ran in TINA-TI because WEBENCH was down (D32), and the WEBENCH auto-design comparison was skipped. Results in [design.md](design.md#phase-3-component-selection); decisions D24–D38.

### Phase 4: Layout (Jan 1 – 14, 2027)

Reproduce the datasheet's layout example faithfully; don't invent.

- Read TI's *Five steps to a great PCB layout for a step-down converter* first.
- Keep the hot loop (input cap → high-side switch → diode) tight; solid ground pour; feedback trace and pot far from the switch node.
- Plenty of copper for the diode; copper and thermal vias for the chip (Q29).
- Barrel jack opening and pot shaft at the board edge.

**Gate:** DRC clean; one outside review (r/PrintedCircuitBoard) addressed. **Order boards by Thu Jan 14, 2027.** Parts are ordered earlier (D34).

### Phase 5: Order + assemble (about Jan 25 – Feb 7, 2027, once boards arrive)

- JLCPCB with expedited shipping; check import fees at checkout. Parts for two builds from Digi-Key (D34).
- Before soldering: measure the output capacitors and inductor with an LCR meter, and log the values, meter settings, and which part goes on which board. Decide Q31.
- Before soldering: check with a multimeter which end of the pot is clockwise. Clockwise should lower the resistance.
- Build unit 1 alone first.

**Gate:** unit 1 assembled; no short from VIN or VOUT to GND.

### Phase 6: Bring-up + characterize (Feb 8 – 28, 2027)

- First power-up from a current-limited bench supply set low, no load. The brick comes after.
- Measure every T-row; save ripple and load-step captures to `media/`.
- Measure the plug-in peak at VIN with the brick; it must stay under 28 V (D27).
- Also log ripple at no load and at 0.05 A (D37).

**Gate:** ledger complete for T1–T10, each pass/fail with board ID; README results filled in.

### Phase 7: Case and panel (after the Phase 6 gate)

3D-printed case, large knob, voltage/current meter, and output jacks (D35). Nothing here starts until the board works. The gate is set with Q32.

### Stretch (after Phase 7)

v2 with adjustable current limiting, making it a true CC/CV supply. Rev 2 of the board if rev 1 needs fixes.

## Open questions

Each answer becomes an entry in [decisions.md](decisions.md). Q4, Q13, Q14, Q19, Q21, and Q22 were answered at the Phase 2 gate (D17–D23); Q3, Q5–Q8, Q10, Q15–Q17, Q20, Q23, and Q25–Q28 at the Phase 3 gate (D24–D33).

| # | Question | By | Notes |
|---|---|---|---|
| Q9 | Test load for 3 A | Phase 5 | Lab electronic load, power resistors (15 V / 3 A is 45 W), or a cheap DC load module? |
| Q29 | Copper and thermal vias for the chip and diode | Phase 4 | The datasheet's maximum Rds(on) is 150 mΩ (typ 80 mΩ). At 15 V / 3 A, 684 kHz, 25 °C ambient, the DDA case estimate rises from 63.76 °C to 83.29 °C (Python), against T9's 85 °C, on TI's test board and before heat from the diode. The diode needs about 44.5 °C/W or better to ambient at 1.5 V / 3 A (Python), and its datasheet lists about 111 °C/W on minimum pads. Give both as much copper as the layout allows. How much copper and how many vias are enough? |
| Q31 | Fit the second 47 µF output ceramic? | Phase 5 | The board has both spots. If the capacitors on hand measure close to typical, one ceramic may be enough. With one ceramic and everything 20 % low, the bank is 214.16 µF at 1.5 V (hand calc), under the 219.86 µF target. Fewer ceramics also raises the 1.5 V crossover. Decide from the LCR measurements. |
| Q32 | Panel parts and case limits | Phase 7 | Leading choices: a DSN-VC288 volt/amp meter (10 A version, powered from VIN) and Pomona 6883 binding posts. Check where the meter's current shunt sits relative to GND and feedback before buying. Does T9 have to pass inside the closed case? |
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
| Parts for two builds, brick, and wall cord (Digi-Key cart 2026-12-27, with shipping, tariff, and tax; not ordered yet) | ~$113 |
| Meter, knob, output jacks, standoffs, case (Phase 7) | not priced yet |
| Test load, if the lab can't lend one (Q9) | $0–40 |
| Soldering iron (e.g., Pinecil), optional | $0–40 |
| **Total** | **~$143–253 before Phase 7 parts** |

## Resources

- [TPS54331 datasheet](https://www.ti.com/lit/ds/symlink/tps54331.pdf): application section, compensation procedure, layout example, thermal data
- TI SLVA477, *Basic Calculation of a Buck Converter's Power Stage*
- TI SLVA057, *Understanding Buck Power Stages in Switchmode Power Supplies*
- TI Analog Applications Journal, *Five steps to a great PCB layout for a step-down converter*
- Linear Technology AN88, *Ceramic Input Capacitors Can Cause Overvoltage Transients*
- Phil's Lab (YouTube): KiCad and buck-converter design
- GreatScott! (YouTube): buck-converter basics
- Tools: KiCad, LTspice, TI WEBENCH Power Designer, TINA-TI, PSpice for TI, JLCPCB, Digi-Key

## Decisions

All decisions are logged in [decisions.md](decisions.md).

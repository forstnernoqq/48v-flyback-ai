# How this design was made: an AI agent designing a power supply from a spec

This document records the experiment behind this repository. An AI agent got a one-page spec and produced a complete, orderable hardware design. A human gave five short messages and reviewed nothing until the end. Everything below comes from the session transcript and the files the agents wrote.

> The design is **untested**. This log describes how the design came about, not whether it works. See the disclaimer in the [README](../README.md).

## 1. Setup

| Item | Detail |
|---|---|
| Agent | Claude (model Claude Opus 5.5) in Claude Code, running in the VS Code extension on Linux |
| Structure | One **coordinator** session, plus **sub-agents** it started for research, the schematic, layout and independent reviews. Each sub-agent got a written brief and reported back in text; the coordinator merged the results and made the decisions. |
| Tools available to the agents | shell, file read/write, web search and page fetch, LCSC/JLC part search via the public `jlcsearch` API, KiCad 10 (`kicad-cli` and KiCad's Python `pcbnew` API, Flatpak), Python with numpy/matplotlib, ImageMagick/rsvg for rendering images the agents then looked at |
| Prior knowledge given | Two "skills" (instruction files with helper scripts) written by the human for earlier projects: a **KiCad workflow** skill (schematic writer, JLC rules and fees, 4-layer layout method, review checklist, export scripts) and a **hardware-plan drawings** skill (SVG drawing library, plan template). The helper scripts used by the generators are copied into [`tools/kicad/`](../tools/kicad/). |
| Duration | 2026-11-25 17:22 to 2026-11-26 ≈ 15:00 (wall clock). Most of that time was waiting for usage limits to reset; see the timeline. |

## 2. Everything the human said

These are the human's messages, verbatim. Typos are kept.

**The brief** (17:22, the only real input; `spec.txt` was already in the folder):

```
You are the coordinator of this project. Feel free to use sub-agents
The pcb spec is in spec.txt and is an isolated 24V to 48V power supply

- Create a plan for this project with diagrams, placement estimates
- choose components available from jlcpcb or mouser. Try to utilize off-the-shelf magnetics; if not possible make sure the core is available on mouser and is easy to wind myself (or with a 3d printed winding helper)
- make the design space efficient
- if using custom magnetics - create a winding diagram
- create a full schematic in kicad (/pcb folder)
- create the design constraints in kicad
- choose a stackup thats feasible and easily available on jlcpcb
- try to keep most placement single sided for cheap assembly
- create a placement and a full layout
- create any mechanical designs with openscad if necessary
- be sure to review plan, schematic and layout

I just want to review the full design once finished
```

**Follow-ups:**

| Time | Message | Effect |
|---|---|---|
| 17:25 | "also be sure to do all necessary calculations and provide them for me to review after / and make sure you're also thinking about parasitics" | The calculation script grew to include leakage, winding capacitance, Coss, diode capacitance, AC copper loss (Dowell), core loss, snubber/clamp sizing and common-mode current through the Y caps. |
| 17:28 | "have you also considered other topologies?" | A topology comparison was added (flyback, push-pull, active-clamp forward, brick; [PLAN.md §2](../PLAN.md#2-topology-decision)). Flyback stayed. |
| 17:50 | "the UA7962-AL is not available from mouser - one thing i didn't consider in the spec: try to make it low profile (30mm max)" | The off-the-shelf Coilcraft transformer the agent had picked was dropped. A new research agent compared low-profile DIY cores at Mouser; the result is the TDK RM10 design (≈ 22 mm tall). |
| 22:22, 08:02, 13:13 | "continue" | Resumed work after usage-limit stops (see §4). |
| next day 15:58 | the request to prepare this repository | – |

The human answered no questions. The agent asked none, because the brief said the human only wanted to review the finished design. Every design decision below was the agent's.

## 3. What the agents did

| # | Agent (brief title) | Output |
|---|---|---|
| – | **Coordinator** | [PLAN.md](../PLAN.md); the calculation script [calc/design_calc.py](../calc/design_calc.py); all drawings ([diagrams/make_diagrams.py](../diagrams/make_diagrams.py)); the winding jig ([mech/winding_jig.scad](../mech/winding_jig.scad)); the isolation design rules in [pcb.kicad_dru](../pcb/pcb.kicad_dru); all decisions; applying review results |
| 1 | Research flyback controller options | [research/controller.md](../research/controller.md): LM5156/LM51561 vs UCC28C4x, TPS40210, LM5022, MAX17596; TI reference design PMP22764 as the anchor |
| 2 | Research transformer magnetics options | [research/magnetics.md](../research/magnetics.md): off-the-shelf PoE flyback transformers (Coilcraft and others) and DIY options |
| 3 | Research power semis and passives on LCSC | [research/parts.md](../research/parts.md): MOSFET, rectifier, capacitors, optos and TVS with LCSC numbers, stock and JLC part classes |
| 4 | Low-profile DIY transformer core on Mouser | [research/magnetics_lowprofile.md](../research/magnetics_lowprofile.md): RM10, RM12, PQ, EFD, EQ, ER cores checked for height, Mouser stock and window; RM10 N87 AL250 chosen |
| 5 | Build KiCad schematic from plan netlist | The 5-sheet schematic, the symbol and footprint libraries, all generated by [pcb/gen/sch_gen.py](../pcb/gen/sch_gen.py), [lib_gen.py](../pcb/gen/lib_gen.py) and [fp_gen.py](../pcb/gen/fp_gen.py); [check_plan.py](../pcb/gen/check_plan.py), which checks the KiCad netlist pin by pin against PLAN §6; [SCHEMATIC_NOTES.md](../pcb/SCHEMATIC_NOTES.md) |
| 6 | Independent review of plan and calculations | [PLAN_REVIEW.md](../PLAN_REVIEW.md): 2 × P1, 9 × P2, several P3 |
| 7 | Independent schematic review | [SCHEMATIC_REVIEW.md](../SCHEMATIC_REVIEW.md): 1 × P1, 3 × P2, 11 × P3 |
| 8 | Layout stage 1: board setup and placement | Stack-up, net classes, outline, placement, power copper, isolation strip, all as scripts ([make_stage1.sh](../pcb/gen/make_stage1.sh)) |
| 9 | Layout stage 2: route, pours, exports | Scripted routing ([route.py](../pcb/gen/route.py)), planes and stitching ([pours.py](../pcb/gen/pours.py)), silkscreen ([silk.py](../pcb/gen/silk.py)), isolation measurement ([iso_check.py](../pcb/gen/iso_check.py)), JLC exports; later it also applied the layout-review fixes |
| 10 | Independent layout review | [LAYOUT_REVIEW.md](../LAYOUT_REVIEW.md): 2 × P1, 2 × P2, 9 × P3 |

The reviewers were fresh agents. They had the documents and the files, but not the reasoning of the agents that wrote them, and they were told not to change anything. Their scripts are in [`review_scratch/`](../review_scratch/).

## 4. Timeline

| When | What happened |
|---|---|
| 25 Nov 17:22 | Brief received. Coordinator reads the spec and starts research agents 1–3 in parallel. |
| 17:25–17:50 | Calculation and parasitics request; topology question; the research picks a Coilcraft UA7962 (off-the-shelf PoE transformer). The human rejects it (not at Mouser) and adds the 30 mm height limit. |
| 17:53 | Agent 4 searches for a low-profile core. TDK RM10 (≈ 19 mm seated) is chosen. |
| ≈ 18:20 | PLAN rev 1 and the first full calculation are done. Schematic agent (5) and plan reviewer (6) start in parallel. |
| evening | **Usage limit reached**; all agents stop. |
| 22:22 | "continue". The plan review comes back with 2 × P1 (opto bias, thermal). The coordinator fixes them in the calculation and the plan (rev 2) and sends the netlist changes to the schematic agent. Schematic reviewer (7) and layout stage 1 (8) start. |
| 23:05 | The coordinator's context window fills up and the conversation is compacted (automatically summarised). Work continues from the summary. |
| night | **Usage limit reached** again; agents stop mid-task. |
| 26 Nov 08:02 | "continue". The agents resume from where they stopped. The schematic review fixes go in, nets are renamed, and layout stage 1 re-imports the nets without losing its placement. |
| 08:25 | Layout stage 2 starts. It routes, pours planes, adds silkscreen and runs DRC to zero (≈ 55 min). |
| 09:21 | Layout reviewer (10) starts. **Usage limit** stops it mid-review. |
| 13:13 | "continue". The review finishes: 2 × P1, 2 × P2. The coordinator decides the fixes: the T1 pin change goes to the schematic agent, everything else to the layout agent. |
| ≈ 14:35 | Final board: DRC 0 / 0 / 0, files re-exported. The coordinator re-runs DRC and ERC itself and reports. |

The active working time was roughly 6–7 hours. The rest of the span was usage-limit waits.

## 5. How the work was checked

The agents could not test anything physically, so every check was on paper or in software:

- **Calculation script, not hand calculations.** [design_calc.py](../calc/design_calc.py) writes [CALCULATIONS.md](../calc/CALCULATIONS.md) with every input next to every result. It covers the operating point at three input voltages, losses (conduction, switching bounded by leakage/Coss, Dowell AC copper loss, Steinmetz core loss, clamp, snubber, diode), transformer geometry and leakage, the small-signal loop at all line/load/CTR corners, closed-loop output impedance for the load step, opto DC bias, protection thresholds, a board-level thermal model and capacitor ripple currents.
- **One netlist as source of truth.** PLAN §6 lists every connection. [check_plan.py](../pcb/gen/check_plan.py) exports the KiCad netlist and compares it pin by pin with that list. It also checks that only T1, the two optos and the two Y caps cross the isolation barrier.
- **KiCad's own checks:** ERC on the schematic; DRC with schematic parity on the board; custom design rules for 3 mm clearance and creepage between any primary and any secondary net class ([pcb.kicad_dru](../pcb/pcb.kicad_dru)).
- **Extra scripted checks:** exact primary-to-secondary copper distance on every layer, including zone fills ([iso_check.py](../pcb/gen/iso_check.py)); a 45°-routing check; loop-area metrics for the two hot loops ([metrics.py](../pcb/gen/metrics.py)).
- **Looking at pictures.** Every drawing, schematic sheet, copper layer and 3D view was rendered to PNG and inspected by the agent (it can read images). This caught overlapping labels, clipped pins and silkscreen collisions that no rule check reports.
- **Three independent reviews** (plan, schematic, layout), each with findings ranked P1 (must fix) / P2 (should fix) / P3 (minor) and a "verified correct" section. Every finding was either fixed or explicitly accepted with a reason; see the review log in [PLAN.md §11](../PLAN.md#11-review-log).

## 6. Mistakes, and who found them

The useful part of the experiment. This table lists the errors the AI made that were caught before the end. "Self" means the agent that made the error found it, usually because a number looked implausible or a render looked wrong.

| Stage | Mistake | Found by | Fix |
|---|---|---|---|
| Magnetics | Picked an off-the-shelf transformer (Coilcraft UA7962) that Mouser does not stock and that is 32.5 mm tall | **Human** | DIY RM10 transformer, Mouser parts, ≈ 22 mm |
| Calculation | Steinmetz core-loss coefficient 1000× too large: core loss came out as 110 W | Self (implausible number) | Corrected units, k = 0.778 |
| Calculation | Loop gain far too high, and the phase-margin metric was wrong (phase not unwrapped) | Self | Proper unwrap; PM = 180° + phase at crossover |
| Calculation | Hard-switching loss formula overstated turn-on/turn-off loss for a flyback with leakage and Coss | Self | Losses bounded by the leakage-limited turn-on and the Coss-limited turn-off |
| Feedback | The first TL431 "fast lane" feedback made the loop gain depend strongly on opto CTR | Self (corner analysis) | Feedback from a 12 V shunt rail, no fast lane |
| Feedback | Gain margin too low at maximum CTR | Self | Added an HF pole capacitor |
| Feedback | **P1:** the opto LED current was too small to pull the controller's COMP pin down in the worst case. The converter could have lost regulation at light load or high CTR | Plan review | New resistor values, DC bias check added to the calculation (margin × 1.7) |
| Thermal | **P1:** the thermal estimate ignored the board heating up as a whole; only local part rises were counted | Plan review | Board-level model; rating set to 40 °C ambient instead of the 50 °C first implied |
| Plan | UVLO could turn on above the 20.4 V minimum input; OVP zener at too low a current; CS filter too slow; 1808 Y caps too small for the 3 mm rule and not safety-rated; transformer window too full to wind by hand; input electrolytic at its ripple limit | Plan review (P2) | All fixed in plan rev 2 |
| Schematic | **P1:** input connector polarity reversed against the footprint's +/− marks (24 V would have gone in backwards through the reverse-polarity FET) | Schematic review | Pins swapped |
| Schematic | COMP pull-up drawing the clamp current to its absolute maximum; nets unnamed, so the isolation rules could not refer to them; snubber resistor footprint too small for its power | Schematic review (P2) | Values changed, all nets named, 2512 footprint |
| Schematic | 1 kΩ opto resistor would pull the 12 V feedback rail down during output OVP, weakening the OVP hysteresis | Schematic review (P3) | 4.7 kΩ; checked in the calculation |
| Layout | Concept board 80 × 46 mm was too optimistic; the part courtyards alone needed nearly all of it | Self (layout agent) | 88 × 52 mm; thermal model updated (it got better) |
| Layout | **P1:** an unconditional "0.09 mm minimum clearance" rule, inherited from the JLC rule template, silently overrode all net-class clearances. Planes sat 0.09 mm from 48 V vias although the documents said 0.3 mm. DRC was clean the whole time | Layout review | Rule removed; minimum moved to board setup; 2 resulting violations fixed |
| Layout | **P1:** with metal screws into a metal chassis, washers would sit 0.3 mm (under solder mask) from primary copper on one side and secondary copper on the other, bridging the 1500 V barrier | Layout author flagged it, layout review made it P1 | Ø13 mm copper keep-outs at all holes |
| Layout | The whole input current went through 2 vias; the transformer core (primary potential) sits 2.65 mm from secondary copper; 3 vias cut a slot into the ground plane right in the primary return path | Layout review (P2/P3) | 8 vias; core accepted with washer + Kapton; vias removed |
| Layout | Secondary hot loop larger than needed because of the chosen transformer pin | Layout review (P3) | Secondary return moved from T1 pin 12 to pin 8: loop 78 → 39 mm² |
| Process | A text patch to the calculation script matched the wrong occurrence and duplicated a block of code; an unmatched parenthesis; a failed patch | Self (script errors) | Fixed and re-run |
| Drawings | Overlapping and clipped labels in diagrams and schematic sheets | Self, by rendering and looking | Moved and re-checked |

The pattern: **every review stage found at least one "must fix" error**, and the reviews found things the authoring agent's own checks could not see. The clearance-rule bug is the clearest case: every automated check passed, and only a reviewer who asked "is 0.3 mm really on the board?" found it.

## 7. Decisions the agent made on its own

A human engineer might have decided these differently. They are listed in [PLAN.md §9](../PLAN.md#9-decisions-made-with-reasons):

- Flyback over push-pull or active-clamp forward, trading about 1 % efficiency for one magnetic part and easier hand-winding.
- LM51561, because it runs directly from 24 V (no auxiliary winding) and has hiccup current limiting.
- A hand-wound transformer rather than a custom-ordered one, following the brief's "easy to wind myself".
- 48 V output as specified, while pointing out that 48 V only covers PoE Type 1 (802.3af), with a documented 54 V variant.
- Rating of 40 °C ambient at full load, about 10 K below the thermal model's limit, because the local thermal resistances are estimates.
- Keeping the clamp resistors at 1 W (no 2 W part in stock at JLC) and adding a bench temperature check instead.
- Accepting the 2.65 mm transformer core distance with an insulating washer and Kapton, rather than changing the transformer.
- Ø13 mm copper keep-outs around the mounting holes, so metal hardware is safe, at the cost of some plane area.

## 8. What worked, and what did not

**Worked well**
- **Generators instead of hand edits.** The schematic and the whole board are built by scripts. When a review demanded a change (a pin swap, a rule fix, larger keep-outs), the agent changed a script and rebuilt in about a minute, without losing placement or routing. It also made the design reproducible: this repository rebuilds to DRC-clean from a clean copy.
- **A single written netlist** (PLAN §6) that the schematic is checked against automatically. Net renames, pin swaps and value changes never drifted between documents and KiCad.
- **Independent reviewers with a P1/P2/P3 format.** They found the most serious errors in this project.
- **Parallel sub-agents** for research and for schematic-versus-review work.
- **Rendering and looking** at every output.

**Did not work so well**
- **Usage limits** stopped all agents three times, mid-task. Resuming worked, because each agent kept its context and its files, but it stretched about 6–7 hours of work over a day.
- **Context limits.** The coordinator's conversation was compacted once. After that it worked from a summary and re-read files when it needed details.
- **Board-size estimate.** The first estimate (80 × 46 mm) was about 20 % too small.
- **Distributor pages.** Mouser pages could not be fetched, so some Mouser part numbers are inferred from search results. JLC/LCSC data came from an API and is reliable.
- **Rule templates are trusted too much.** The clearance bug came from a shared template that had worked on earlier, low-voltage boards.

**Not possible for the agent at all**
- Building, measuring and testing anything: transformer leakage, ringing, loop response, temperatures, EMC, hipot.
- Holding a real connector or transformer former against a 1:1 printout to confirm a footprint.
- Checking part rotations in JLC's assembly preview, which needs the JLC web interface.

## 9. What a human still has to do

1. Read the design. The human's own review of the finished design is the last check, and it had not happened when this repository was prepared.
2. Print the T1 and J1 footprints 1:1 and compare them with the real parts.
3. Order, check the JLC placement preview, wind a transformer and measure it (Lp, leakage, hipot) before fitting it.
4. Bring the board up following [PLAN.md §10](../PLAN.md#10-bench-checks-after-assembly), from a current-limited supply.
5. Feed the measurements back. The calculation script is built to be re-run with measured leakage, CTR and thermal values.

## 10. Numbers

| Item | Count |
|---|---|
| Human messages | 5 with content, plus 3 × "continue" |
| Questions the agent asked the human | 0 |
| Sub-agents started | 10 (4 research, 1 schematic, 2 layout, 3 reviews) |
| Review findings rated P1 (must fix) | 5: 2 plan, 1 schematic, 2 layout; all fixed |
| Schematic | 5 sheets, 41 nets, 238 connected pins; ERC 0 |
| Board | 88 × 52 mm, 4 layers, 91 assembled parts + 5 hand-fit; 230 track segments, 0 % off 45°; ≈ 180 stitching vias; DRC 0 errors / 0 unconnected / 0 parity |
| Isolation (measured in the layout) | ≥ 3.00 mm copper-to-copper on every layer, 4.28 mm on the top layer |
| Board rebuild from scripts | ≈ 1 minute |

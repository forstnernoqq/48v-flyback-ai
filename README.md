# 48V_Supply: an isolated 24 V → 48 V / 72 W PoE supply, designed by an AI agent from a text spec

> [!WARNING]
> **This board has not been built or tested. Nothing in this repository has been checked on real hardware.**
>
> - The performance numbers (efficiency, ripple, loop stability, temperatures) are **calculated** from models and datasheet values, not measured.
> - The design has **not** been safety-certified, hipot-tested or EMC-tested. The 1500 VAC isolation is a design target, not a verified property.
> - The schematic, layout, calculations and documents were produced by an AI agent (see [docs/AI_PROCESS.md](docs/AI_PROCESS.md)). AI-made reviews found real errors at every stage; more may remain.
> - The circuit handles 72 W, switches 100 V-class nodes at 252 kHz and is meant to sit between a 24 V supply and powered Ethernet equipment. Faults can cause fire, damaged equipment or electric shock on the isolated side.
>
> Use it only as a starting point or as a case study. If you build one, follow the bench checks in [PLAN.md §10](PLAN.md#10-bench-checks-after-assembly) and use a current-limited supply. No warranty of any kind.

![Routed board, 3D top view](pcb/plots/3d_top.png)

## What this repository is

This repository has two purposes:

1. **A complete open hardware design:** an isolated DC/DC converter for a 4-port Power-over-Ethernet PSE (24 V in, 48 V / 1.5 A out). It includes calculations, a KiCad 10 schematic and 4-layer layout, JLCPCB order files, a hand-wound transformer with a winding diagram, and a 3D-printable winding jig.
2. **A record of an experiment.** The whole design was made by an AI coding agent (Claude, running in Claude Code with sub-agents). Its only input was the one-page spec in [`spec.txt`](spec.txt) plus five short messages from a human. Every intermediate document, every independent AI review and every fix is kept, so you can follow how the design came about, including the mistakes. The experiment log is in [docs/AI_PROCESS.md](docs/AI_PROCESS.md).

The human did not draw, place, route or calculate anything, and was not asked any design questions (the brief said "I just want to review the full design once finished"). The human's whole input was:
- the brief;
- one request to include all calculations and parasitics;
- one question about other topologies;
- two constraints added mid-way: Mouser-only magnetics and a 30 mm height limit;
- "continue" after usage-limit interruptions.

## The spec and how the design meets it

[`spec.txt`](spec.txt) asks for an isolated 24 V → 48 V supply for a 4-port PoE PSE. Calculated results (from [calc/CALCULATIONS.md](calc/CALCULATIONS.md)):

| Requirement | Spec | Design (calculated, **not measured**) |
|---|---|---|
| Input | 20.4–27.6 V (24 V nominal) | UVLO on 18.5 V / off 17.0 V; input OVP ≈ 31 V; reverse-polarity P-FET; 8 A fuse; TVS |
| Output | 48 V, 1.5 A, 72 W | 47.9 V set point, sensed before the post filter |
| Isolation | ≥ 1500 VAC | 3 mm copper-free gap on all 4 layers; TIW secondary; 5 kV optos; Y2 safety caps |
| Ripple | < 50 mVpp | ≈ 4 mVpp switching ripple after the LC post filter (HF spikes come on top) |
| Load transient | ≤ 2 % | 1.47 % worst case for a 0 → 1.5 A step |
| Efficiency | ≥ 90 % | 92.0 / 92.4 / 92.5 % at 20.4 / 24 / 27.6 V |
| Protection | UVLO, OVP, OCP | input UVLO + OVP, output OVP (56.3 V, with hysteresis), cycle-by-cycle current limit + hiccup |
| Cooling | natural convection | 72 W up to 40 °C ambient, board vertical, still air (model limit ≈ 50 °C) |
| Added by the human | magnetics from Mouser, height ≤ 30 mm | hand-wound TDK RM10 transformer, all core parts from Mouser; ≈ 22 mm tallest part |

Loop stability over all line, load and opto-CTR corners: phase margin ≥ 56°, gain margin ≥ 14 dB.

## Design at a glance

![Block diagram](diagrams/block.svg)

- **Topology:** isolated flyback, continuous conduction, peak current mode, 252 kHz. Push-pull, active-clamp forward and a ready-made brick were compared ([PLAN.md §2](PLAN.md#2-topology-decision)). Flyback won on part count and because it needs only one magnetic part, which you wind yourself.
- **Controller:** TI LM51561 (LM5156 family, hiccup current limit), powered directly from the 24 V input, so no auxiliary winding.
- **Power stage:** 100 V MOSFET (BSC070N10NS5), RCD clamp plus SMBJ45A hard clamp, 7 mΩ sense resistor with Kelvin connection, 200 V Schottky rectifier (V10P20) with RC snubber, LC post filter.
- **Feedback:** TL431 + optocoupler, powered from a 12 V shunt rail (no "fast lane"), type-2 compensation. A second TL431 + opto handles output OVP by pulling the controller's UVLO pin low.
- **Transformer T1:** TDK RM10, N87 ferrite, factory gap (AL 250 nH). Primary 6 turns (two halves in parallel) of 60 × 0.1 mm Litz wire, secondary 12 turns of 0.5 mm triple-insulated wire, interleaved P/2–S–P/2. Lp = 9 µH, calculated leakage 79 nH.
- **PCB:** 88 × 52 mm, 4 layers (JLCPCB JLC04161H-7628, 1.6 mm, 1 oz outer / 0.5 oz inner), all SMD parts on the top side for JLC assembly. T1, the two connectors and the two Y caps are hand-soldered.

| Power stage | Transformer winding |
|---|---|
| ![Power stage](diagrams/power_stage.svg) | ![Winding diagram](diagrams/winding.svg) |

## Repository map

| Path | What it is |
|---|---|
| [`spec.txt`](spec.txt) | The input spec, unchanged |
| [`PLAN.md`](PLAN.md) | The design plan: requirements, topology choice, transformer, parts, **netlist (source of truth)**, PCB rules, cost, decisions, bench checks, review log |
| [`calc/`](calc/) | [`design_calc.py`](calc/design_calc.py) computes everything and writes [`CALCULATIONS.md`](calc/CALCULATIONS.md), [`bode.svg`](calc/bode.svg), [`transient.svg`](calc/transient.svg) and `operating.json` |
| [`diagrams/`](diagrams/) | SVG drawings generated by [`make_diagrams.py`](diagrams/make_diagrams.py): block diagram, power stage, feedback, winding diagram, placement concept |
| [`pcb/`](pcb/) | KiCad 10 project: schematic (5 sheets), board, project libraries, design rules ([`pcb.kicad_dru`](pcb/pcb.kicad_dru)) |
| [`pcb/gen/`](pcb/gen/) | Python generators that build the schematic and the whole board from scratch (see below) |
| [`pcb/plots/`](pcb/plots/) | Schematic as [PDF](pcb/plots/schematic.pdf) and [SVG per sheet](pcb/plots/schematic_svg/), copper/silk layer images, 3D renders, for viewing without KiCad |
| [`pcb/jlcpcb/`](pcb/jlcpcb/) | Gerbers, drill files, BOM and placement file for JLCPCB, with an [order README](pcb/jlcpcb/README.md) |
| [`pcb/SCHEMATIC_NOTES.md`](pcb/SCHEMATIC_NOTES.md) | Schematic design notes and the full parts table with LCSC numbers |
| [`pcb/LAYOUT_NOTES.md`](pcb/LAYOUT_NOTES.md) | Layout notes: stack-up, net classes, placement reasoning, routing, isolation measurements, review fixes |
| [`mech/`](mech/) | OpenSCAD transformer winding jig ([`winding_jig.scad`](mech/winding_jig.scad)) and ready STL files |
| [`research/`](research/) | The agents' research notes: controller comparison, magnetics (off-the-shelf and low-profile DIY), parts on LCSC. Datasheets are not included, see [`research/DATASHEETS.md`](research/DATASHEETS.md) |
| [`PLAN_REVIEW.md`](PLAN_REVIEW.md), [`SCHEMATIC_REVIEW.md`](SCHEMATIC_REVIEW.md), [`LAYOUT_REVIEW.md`](LAYOUT_REVIEW.md) | The three independent AI reviews, unedited, with findings ranked P1/P2/P3 |
| [`review_scratch/`](review_scratch/) | The reviewers' own check scripts (sensitivity model, netlist parser, layout analysis) referenced from the reviews |
| [`docs/AI_PROCESS.md`](docs/AI_PROCESS.md) | The experiment log: prompts, agents, timeline, decisions, errors found and fixed, what worked and what did not |
| [`tools/kicad/`](tools/kicad/) | Small helper scripts the generators use (kicad-cli/pcbnew wrappers, schematic writer, JLC export) |

Some documents mention `scratch/`, `route_job/` or `research/ds*/` paths. Those were working folders (renders, intermediate boards, datasheet PDFs) and are not part of the repository. The generators recreate the scratch files.

## Rebuilding everything from the sources

Everything except the research notes and reviews is generated by scripts. That was deliberate: when a review found a problem, the agent fixed the generator and rebuilt, rather than hand-editing KiCad files.

Requirements:
- Python 3 with `numpy` and `matplotlib`.
- KiCad 10 (`kicad-cli`, plus KiCad's Python with `pcbnew`). On Linux the Flatpak `org.kicad.KiCad` is detected automatically. With a native install, `kicad-cli` must be on `PATH` and `python3 -c "import pcbnew"` must work (or set `KPY_PY=/path/to/kicad/python`). You can also set `KCLI_BIN` and `KPY_BIN` directly; see [`tools/kicad/scripts/kenv.sh`](tools/kicad/scripts/kenv.sh). The Windows path in `tools/kicad/env/windows.sh` is untested.
- For layer renders: `rsvg-convert` and ImageMagick. For the jig: OpenSCAD.

```sh
# calculations -> calc/CALCULATIONS.md, bode.svg, transient.svg, operating.json
python3 calc/design_calc.py
# drawings -> diagrams/*.svg
python3 diagrams/make_diagrams.py
# symbol + footprint libraries and the 5 schematic sheets, then the netlist check against PLAN.md §6
cd pcb
python3 gen/lib_gen.py && python3 gen/fp_gen.py && python3 gen/sch_gen.py
python3 gen/check_plan.py                     # must print RESULT: PASS
# whole board: netlist -> net classes -> placement -> power copper -> routing -> planes -> silk -> DRC -> isolation check
sh gen/make_stage2.sh                         # about 1 minute; copies the result to pcb.kicad_pcb only if DRC is clean
EXPORT=1 SKIP_STAGE1=1 sh gen/make_stage2.sh  # also writes jlcpcb/ (Gerbers, BOM, CPL) and renders
# winding jig parts
openscad -D 'PART="mandrel"' -o mandrel.stl ../mech/winding_jig.scad
```

The board build was tested from a clean copy of this folder before publishing. It reproduced DRC with 0 errors, 0 unconnected items and 0 schematic-parity issues. Two warnings remain: `lib_footprint_mismatch` for D6 and J2, where the silkscreen was trimmed on the board only. The schematic regenerates identically except for random wire UUIDs.

> Do not edit `pcb.kicad_pcb` or the `.kicad_sch` files in KiCad and then rerun the generators: they overwrite the files. Either change the generators, or stop using them and continue by hand in KiCad.

## Ordering and building

- **PCB + assembly:** upload `pcb/jlcpcb/pcb_jlcpcb_gerbers.zip`, `pcb_BOM_JLC.csv` and `pcb_CPL_JLC.csv` to JLCPCB. Use the settings in [pcb/jlcpcb/README.md](pcb/jlcpcb/README.md): 4 layers, JLC04161H-7628, ENIG, top-side assembly. The BOM has 91 parts on 59 lines; 29 of them are "extended" parts (≈ $89 loading fee).
  - Check part rotations in JLC's placement preview; the README has a pin-1 table.
  - **Before ordering:** print the T1 and J1 footprints 1:1 and compare them with the real parts.
- **Hand-fit parts:** T1 (custom), J1 (XT30PW-M), J2 (JST VH 2-pin), C18/C19 (Y2 1 nF, 10 mm pitch).
- **Transformer parts from Mouser:**

  | Part | TDK number |
  |---|---|
  | Core set | B65813J0250A087 |
  | Coil former | B65814C1512T001 |
  | Clamps (2 per transformer) | B65814B2203X000 |
  | Insulating washer (recommended) | B65814B2005X000 |

  Wire (Litz 60 × 0.1 mm, TIW 0.5 mm) comes from a wire distributor. See [PLAN.md §4](PLAN.md#4-transformer-t1-custom-hand-wound).
- **Winding:** follow [`diagrams/winding.svg`](diagrams/winding.svg). The secondary starts at **pin 8** (moved from pin 12 after the layout review). Wind to the board's pin map, not to the former's moulded pin-1 mark. The jig in [`mech/`](mech/) holds the former on an M5 threaded rod, with an index wheel for counting turns.
- **Estimated cost:** ≈ €265 for 5 assembled boards including the transformer parts and wire spools, about €53 per board ([PLAN.md §8](PLAN.md#8-cost-estimate-5-boards-jlc-economic-eur-estimate)).

## Open items and known risks

These are the points the design and its reviews could not settle on paper:

1. **Everything is untested.** See the bench-check list in [PLAN.md §10](PLAN.md#10-bench-checks-after-assembly): transformer inductance and leakage, switch-node ringing, load-step test, thermal run, protection trips, 1500 VAC hipot, hot-plug.
2. **Transformer leakage** drives clamp loss and efficiency. The design allows +50 % over the calculated 79 nH; a sloppy winding can exceed that.
3. **T1 core-to-secondary distance is 2.65 mm**, below the 3 mm board rule. The secondary pin positions fix this. Mitigation: insulating washer, Kapton on the secondary-facing core sides, and a hipot test. It is accepted, not solved.
4. **Thermal numbers rely on estimated local thermal resistances.** The 40 °C rating keeps about 10 K margin to the model's limit. The clamp resistors (R2–R5) and the clamp TVS (D11) need a temperature check.
5. **48 V output only covers IEEE 802.3af (Type 1).** For 802.3at (Type 2), set 54 V: change R27, R31 and D7 as described in [PLAN.md §0](PLAN.md#0-summary), then re-run the calculations.
6. **Mounting holes:** each has a Ø13 mm copper keep-out, so metal M3 screws with washers up to Ø7 mm keep 3 mm to copper on both sides of the barrier.
7. Some Mouser part numbers were inferred from search results, because Mouser pages could not be fetched; check them before ordering.

## License

No license has been chosen yet. Until a `LICENSE` file is added, the default "all rights reserved" applies.

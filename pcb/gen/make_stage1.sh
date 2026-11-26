#!/bin/sh
# make_stage1.sh: rebuild the stage-1 board from the schematic (netlist -> net classes -> footprints -> placement ->
# power copper -> DRC). Run from anywhere with KiCad closed. Output: route_job/stage1/stage1.kicad_pcb,
# copied to route_job/stage1.kicad_pcb and pcb.kicad_pcb.
set -e
cd "$(dirname "$0")/.."
K="${KICAD_SCRIPTS:-$(pwd)/../tools/kicad/scripts}"   # bundled helper scripts (tools/kicad)
mkdir -p scratch/l1 route_job/stage1
python3 gen/fp_gen.py >/dev/null                     # project footprints (T1, F1) -> pcb.pretty
$K/kcli sch export netlist --format kicadxml -o scratch/l1/pcb.xml pcb.kicad_sch >/dev/null
python3 gen/netclasses.py scratch/l1/pcb.xml
$K/kpy gen/build_board.py scratch/l1/pcb.xml scratch/l1/built.kicad_pcb
$K/kpy gen/geom_dump.py >/dev/null
python3 gen/plan_view.py scratch/l1/plan.png
cp pcb.kicad_pro route_job/stage1/stage1.kicad_pro
cp pcb.kicad_dru route_job/stage1/stage1.kicad_dru
$K/kpy gen/place.py scratch/l1/built.kicad_pcb route_job/stage1/stage1.kicad_pcb
cp route_job/stage1/stage1.kicad_pcb route_job/stage1.kicad_pcb
[ -n "$NO_LIVE" ] || cp route_job/stage1/stage1.kicad_pcb pcb.kicad_pcb   # NO_LIVE=1: leave pcb.kicad_pcb alone (make_stage2.sh)
$K/kcli pcb drc --severity-all --schematic-parity --format json -o scratch/l1/drc.json route_job/stage1/stage1.kicad_pcb >/dev/null || true
python3 $K/drc_summary.py scratch/l1/drc.json

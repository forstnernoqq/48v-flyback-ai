#!/bin/sh
# make_stage2.sh: stage 1 (placement + power copper, gen/make_stage1.sh with NO_LIVE=1) -> routes (gen/route.py)
# -> planes / vias / thermal copper (gen/pours.py) -> silkscreen (gen/silk.py) -> DRC. Run from anywhere, KiCad closed.
# Output: route_job/stage2/stage2.kicad_pcb. Only when DRC shows 0 errors and 0 unconnected is it copied to
# pcb.kicad_pcb (the old board goes to scratch/l2/pcb.kicad_pcb.bak) and checked again with schematic parity.
#   SKIP_STAGE1=1  reuse route_job/stage1/stage1.kicad_pcb      EXPORT=1  also JLC files (jlcpcb/) and renders
set -e
cd "$(dirname "$0")/.."
K="${KICAD_SCRIPTS:-$(pwd)/../tools/kicad/scripts}"   # bundled helper scripts (tools/kicad)
J=route_job/stage2
mkdir -p $J scratch/l2
[ -n "$SKIP_STAGE1" ] || NO_LIVE=1 sh gen/make_stage1.sh
for n in s2_route s2_pours stage2; do                 # rules next to every intermediate (zone fill uses them)
  cp pcb.kicad_pro $J/$n.kicad_pro; cp pcb.kicad_dru $J/$n.kicad_dru
done
rm -f $J/s2_route.kicad_pcb $J/s2_pours.kicad_pcb $J/stage2.kicad_pcb   # kpy does not pass exit codes: test outputs
$K/kpy gen/route.py route_job/stage1/stage1.kicad_pcb $J/s2_route.kicad_pcb; test -f $J/s2_route.kicad_pcb
$K/kpy gen/pours.py $J/s2_route.kicad_pcb $J/s2_pours.kicad_pcb; test -f $J/s2_pours.kicad_pcb
$K/kpy gen/silk.py $J/s2_pours.kicad_pcb $J/stage2.kicad_pcb; test -f $J/stage2.kicad_pcb
$K/kpy $K/angles.py $J/stage2.kicad_pcb
$K/kcli pcb drc --severity-all --refill-zones --save-board --format json -o scratch/l2/drc_stage2.json $J/stage2.kicad_pcb >/dev/null || true
python3 $K/drc_summary.py scratch/l2/drc_stage2.json | grep -v lib_footprint_issues || true
ok=$(python3 -c "
import json; d=json.load(open('scratch/l2/drc_stage2.json'))
e=[v for v in d['violations'] if v['severity']=='error']; print('yes' if not e and not d['unconnected_items'] else 'no')")
if [ "$ok" != yes ]; then echo "DRC not clean: pcb.kicad_pcb left unchanged"; exit 1; fi
cp pcb.kicad_pcb scratch/l2/pcb.kicad_pcb.bak
cp $J/stage2.kicad_pcb pcb.kicad_pcb
$K/kcli pcb drc --severity-all --schematic-parity --all-track-errors --format json -o scratch/l2/drc_final.json pcb.kicad_pcb >/dev/null || true
echo "final DRC (pcb.kicad_pcb, with schematic parity):"
python3 $K/drc_summary.py scratch/l2/drc_final.json
$K/kpy gen/iso_check.py pcb.kicad_pcb
if [ -n "$EXPORT" ]; then
  sh $K/export_jlcpcb.sh pcb.kicad_pcb jlcpcb
  sh $K/render.sh pcb.kicad_pcb scratch/l2/render 14 >/dev/null
  for side in top bottom; do
    $K/kcli pcb render --side $side --quality high --width 2400 --height 1500 -o scratch/l2/render/3d_$side.png pcb.kicad_pcb >/dev/null 2>&1 || true
  done
fi

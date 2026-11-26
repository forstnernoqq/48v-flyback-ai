# Datasheets and reference documents used (not included)

The agents downloaded these documents into `research/ds/`, `research/ds2/` and `research/ds_lp/` while working. They are
vendor copyright and are **not** included in this repository. Get them from the manufacturer's website (or the LCSC part
page) by the part or document number. Paths in the research notes and reviews that point into `research/ds*/` refer to
these files.

| File (as referenced) | Document |
|---|---|
| `ds/lm5156.pdf`, `ds/lm5156h.pdf` | TI LM5156 / LM5156H wide-VIN boost/flyback/SEPIC controller datasheets (LM51561 is the hiccup variant) |
| `ds/lm5155.pdf` | TI LM5155 controller datasheet |
| `ds/snva866_LM5155_isolated_flyback.pdf` | TI application report SNVA866, isolated flyback design with LM5155 (the small-signal model used in calc §6) |
| `ds/tidt115_PMP22764.pdf`, `ds/PMP22764_TIDM847.pdf`, `ds/PMP22764_TIDM848.pdf` | TI reference design PMP22764 (24 V → 56 V / 70 W flyback): test report, schematic, BOM |
| `ds/PMP20497_BOM.pdf`, `ds/PMP7361_TIDRIY5_BOM.pdf` | TI reference designs PMP20497, PMP7361 (BOMs, for comparison) |
| `ds/lm5020.pdf`, `ds/lm5021.pdf`, `ds/lm5022.pdf`, `ds/tps40210.pdf`, `ds/ucc28c43.pdf` | Other controllers compared in `controller.md` |
| `ds/coilcraft_ua7962.pdf`, `ds/coilcraft_poe*.pdf`, `ds/coilcraft_ga3136.pdf`, `ds/coilcraft_transsel.pdf`, `ds/coilcraft_Doc1496_POE_PD.pdf` | Coilcraft PoE / flyback transformer datasheets (off-the-shelf option, rejected) |
| `ds/tdk_rm_10.pdf`, `ds/tdk_rm_12.pdf`, `ds/tdk_pq_*.pdf`, `ds/tdk_efd_30_15_9.pdf`, `ds/tdk_eq_30_8_20.pdf`, `ds/tdk_er_28_17_11.pdf`, `ds/tdk_etd_29_16_10.pdf` | TDK (EPCOS) ferrite core and accessory data books for the cores compared in `magnetics_lowprofile.md` |
| `ds_lp/fxc_rm10.pdf` | Ferroxcube RM10 core and coil former data |
| `ds/block_TEX-E_CU-TIW_100_0_60.pdf` | Block / Furukawa TEX-E triple-insulated wire data |
| `ds2/v10p20.pdf` | Vishay V10P20 Schottky rectifier (TO-277A) |

Other datasheets (MOSFET, optos, TL431, capacitors, connectors) were read from their LCSC part pages; the LCSC numbers are
in `pcb/SCHEMATIC_NOTES.md`.

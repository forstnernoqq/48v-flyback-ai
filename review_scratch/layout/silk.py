import sys,pcbnew
b=pcbnew.LoadBoard(sys.argv[1]);T=pcbnew.ToMM
for fp in b.GetFootprints():
    r=fp.Reference()
    if r.IsVisible() and r.GetLayer() in (pcbnew.F_SilkS,pcbnew.B_SilkS): print('visible ref on silk',fp.GetReference())
for d in b.GetDrawings():
    if d.GetLayer() in (pcbnew.F_SilkS,pcbnew.B_SilkS) and d.Type()==pcbnew.PCB_TEXT_T:
        print(d.GetLayerName(), repr(d.GetText()), round(T(d.GetPosition().x)-100,1), round(T(d.GetPosition().y)-100,1), 'h',round(T(d.GetTextHeight()),2),'t',round(T(d.GetTextThickness()),2))

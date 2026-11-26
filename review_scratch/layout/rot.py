import sys, pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); T=pcbnew.ToMM
for fp in sorted(b.GetFootprints(), key=lambda f:f.GetReference()):
    if fp.IsExcludedFromPosFiles() or fp.IsDNP(): continue
    ref=fp.GetReference()
    if ref[0] in 'RC' and 'CP_' not in fp.GetFPIDAsString() and 'C_1210' not in fp.GetFPIDAsString() and '2512' not in fp.GetFPIDAsString(): continue
    x,y=T(fp.GetPosition().x),T(fp.GetPosition().y)
    pass
    # fab bbox from graphics
    xs=[];ys=[]
    for g in fp.GraphicalItems():
        if g.GetLayer()==pcbnew.F_Fab and g.Type()!=pcbnew.PCB_TEXT_T and g.Type()!=pcbnew.PCB_FIELD_T:
            bb=g.GetBoundingBox(); xs+= [T(bb.GetLeft()),T(bb.GetRight())]; ys+=[T(bb.GetTop()),T(bb.GetBottom())]
    cx=(min(xs)+max(xs))/2 if xs else x; cy=(min(ys)+max(ys))/2 if ys else y
    p1=[p for p in fp.Pads() if p.GetNumber() in ('1','A')]
    s=''
    if p1:
        px,py=T(p1[0].GetPosition().x)-x,T(p1[0].GetPosition().y)-y
        s=f'pad1 at ({px:+.2f},{py:+.2f})'
    print(f'{ref:4s} {fp.GetFPIDAsString().split(":")[1][:34]:34s} rot {fp.GetOrientationDegrees():6.1f} fab-centre offset ({cx-x:+.2f},{cy-y:+.2f}) {s}')

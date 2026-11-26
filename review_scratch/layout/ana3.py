import sys, math, pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); T=pcbnew.ToMM; K=[b]; ERR=pcbnew.FromMM(0.005)
LAY={'F.Cu':pcbnew.F_Cu,'In1.Cu':pcbnew.In1_Cu,'In2.Cu':pcbnew.In2_Cu,'B.Cu':pcbnew.B_Cu}
def circ(x,y,r):
    s=pcbnew.SHAPE_POLY_SET();K.append(s);s.NewOutline()
    for i in range(72):
        a=2*math.pi*i/72; s.Append(pcbnew.FromMM(x+r*math.cos(a)),pcbnew.FromMM(y+r*math.sin(a)))
    return s
for ref in ('H1','H2','H3','H4'):
    fp=b.FindFootprintByReference(ref); x,y=T(fp.GetPosition().x),T(fp.GetPosition().y)
    c=circ(x,y,6.5)
    out=[]
    for ln,l in LAY.items():
        for z in b.Zones():
            if z.GetIsRuleArea() or not z.IsOnLayer(l): continue
            f=pcbnew.SHAPE_POLY_SET(z.GetFilledPolysList(l));K.append(f)
            f.BooleanIntersection(c); a=f.Area()/1e12
            if a>0.05: out.append(f'{ln}:{z.GetNetname()} {a:.1f}mm2')
    pads=[f'{p.GetParentFootprint().GetReference()}.{p.GetNumber()}({p.GetNetname()})' for f2 in b.GetFootprints() for p in f2.Pads() if f2.GetReference()!=ref and math.hypot(T(p.GetPosition().x)-x,T(p.GetPosition().y)-y)<6.5+max(T(p.GetSize(pcbnew.F_Cu).x),T(p.GetSize(pcbnew.F_Cu).y))/2]
    vias=sum(1 for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and math.hypot(T(t.GetPosition().x)-x,T(t.GetPosition().y)-y)<6.5+0.3)
    trk=set(t.GetNetname() for t in b.GetTracks() if t.Type()!=pcbnew.PCB_VIA_T and min(math.hypot(T(t.GetStart().x)-x,T(t.GetStart().y)-y),math.hypot(T(t.GetEnd().x)-x,T(t.GetEnd().y)-y))<7)
    print(ref,'Ø13 keep-out would remove:',out,'pads',pads,'vias',vias,'track nets',trk)
# L1.2 island vias
l1=b.FindFootprintByReference('L1'); p2=[p for p in l1.Pads() if p.GetNumber()=='2'][0]
px,py=T(p2.GetPosition().x),T(p2.GetPosition().y)
print('L1.2',px-100,py-100, 'VIN vias within 4.5mm:',[(round(T(t.GetPosition().x)-100,2),round(T(t.GetPosition().y)-100,2),T(t.GetWidth(pcbnew.F_Cu)),T(t.GetDrillValue())) for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()=='VIN' and math.hypot(T(t.GetPosition().x)-px,T(t.GetPosition().y)-py)<4.5])
for z in b.Zones():
    if z.GetNetname()=='VIN' and z.IsOnLayer(pcbnew.F_Cu):
        bb=z.GetBoundingBox(); print('VIN F zone bbox',T(bb.GetLeft())-100,T(bb.GetTop())-100,T(bb.GetRight())-100,T(bb.GetBottom())-100, round(z.GetFilledArea()/1e12,1))
# vias per net summary by size
import collections
c=collections.Counter((t.GetNetname(),T(t.GetWidth(pcbnew.F_Cu)),T(t.GetDrillValue())) for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T)
for k,v in sorted(c.items()): print(k,v)
# U1 pads
u1=b.FindFootprintByReference('U1')
for p in u1.Pads(): print('U1',p.GetNumber(),p.GetNetname(),round(T(p.GetPosition().x)-100,2),round(T(p.GetPosition().y)-100,2))

import numpy as np
import dc
P=dc.P
fr=np.logspace(1,5.3,3000); w=2*np.pi*fr
def run(tag):
    out=[]
    for vin,io,ctr in ((20.4,1.5,1.4),(20.4,1.5,4.0),(27.6,1.5,4.0),(24,0.5,4.0),(27.6,0.15,1.4)):
        op,L,eta=dc.iterate_eta(vin,io)
        t=dc.plant(w,op,48/io)[0]*dc.feedback(w,ctr)
        m=dc.loop_metrics(fr,t)
        out.append(f"{vin}/{io}/C{ctr}: {m['fc']/1e3:.2f}k PM{m['pm']:.0f} GM{m['gm'] if m['gm'] is None else round(m['gm'],1)}")
    print(tag, "; ".join(out))
for rl,rz,cz,chf in ((1.5e3,15e3,68e-9,470e-12),):
    P.update(r_led=rl,r_z=rz,c_z=cz,c_hf=chf,c_p=3.3e-9)
    for esr in (0.05,0.15,0.3):
        P['co2_bulk_esr']=esr; run(f"Rled{rl:.0f} Rz{rz:.0f} Cz{cz*1e9:.0f}n CHF{chf*1e12:.0f}p ESR{esr}")

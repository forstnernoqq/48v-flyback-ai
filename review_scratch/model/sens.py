import numpy as np, math
import dc
P=dc.P
fr=np.logspace(1,5.3,3000); w=2*np.pi*fr
def run(tag):
    out=[]
    for vin,io,ctr in ((20.4,1.5,1.4),(20.4,1.5,4.0),(27.6,1.5,4.0),(24,0.5,4.0),(27.6,0.15,4.0)):
        op,L,eta=dc.iterate_eta(vin,io)
        t=dc.plant(w,op,48/io)[0]*dc.feedback(w,ctr)
        m=dc.loop_metrics(fr,t)
        out.append(f"{vin}/{io}/CTR{ctr}: fc={m['fc']/1e3:.2f}k PM={m['pm']:.0f} GM={m['gm'] if m['gm'] is None else round(m['gm'],1)}")
    print(tag, "; ".join(out))
run("baseline")
for esr in (0.05,0.08,0.3):
    P['co2_bulk_esr']=esr; run(f"C29 ESR {esr}")
P['co2_bulk_esr']=0.15
for co in (1.5e-9,6.8e-9):
    P['c_opto']=co; run(f"Copto {co}")
P['c_opto']=3.3e-9
# proposed fix: Rpu 4.7k, Rled 2.0k, Rz 15k, Cz 68n
P.update(r_pu=4.7e3,r_led=2.0e3,r_z=15e3,c_z=68e-9); run("fix Rpu4.7k Rled2k Rz15k Cz68n")
P.update(r_z=12e3,c_z=82e-9); run("fix Rz12k Cz82n")
# clamp vs leakage
for llk in (86e-9,130e-9,200e-9,250e-9):
    op,_,_=dc.iterate_eta(20.4,1.5); ipk=op['ipk']; vor=op['vor']
    k=1175*0.5*llk*ipk**2*dc.P['fsw']; vc=(vor+math.sqrt(vor**2+4*k))/2
    p=vc**2/1175
    op2,_,_=dc.iterate_eta(27.6,1.5); k2=1175*0.5*llk*op2['ipk']**2*dc.P['fsw']; vc2=(vor+math.sqrt(vor**2+4*k2))/2
    print(f"Llk {llk*1e9:.0f}nH: Vc(20.4)={vc:.1f} Pclamp={p:.2f}W per R {p/4:.2f}W; VDS(27.6)={27.6+vc2:.1f}")
# post filter resonance
print("L2-C29 resonance", 1/(2*np.pi*math.sqrt(2.2e-6*(220e-6+2.2e-6))))

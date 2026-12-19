#!/usr/bin/env python3
"""U11-S23/S24 pilot: component-resolved dipole fluctuation in a binary mixture.

M = M_A + M_B
<M^2> = <M_A^2> + <M_B^2> + 2<M_A.M_B>
      = self_A + cross_AA + self_B + cross_BB + cross_AB
Reports AA / BB / AB contributions and the component correlation coefficient.

Fixed-charge openff-2.1.0 + NAGL AM1-BCC; NVT 298.15 K; PME.
"""
from __future__ import annotations
import argparse, json, math, time
from pathlib import Path
import numpy as np

WS=Path(__file__).resolve().parents[4]
OUT=WS/"07_runs/07_液相MD/u11_mixture"; OUT.mkdir(parents=True,exist_ok=True)
E=1.602176634e-19; EPS0=8.8541878128e-12; KB=1.380649e-23; NA=6.02214076e23
FF="openff-2.1.0.offxml"; CM="openff-gnn-am1bcc-1.0.0.pt"
SPEC={"water":("O",0.997,18.015),"dmso":("CS(C)=O",1.100,78.13),"dmf":("CN(C)C=O",0.944,73.09),
      "ethanol":("CCO",0.789,46.07),"formamide":("NC=O",1.133,45.04),"acetonitrile":("CC#N",0.786,41.05),"ethylene_glycol":("OCCO",1.113,62.07)}

def build_mix(specA,specB,nA,nB,T,platform):
    import openmm, openmm.app as app, openmm.unit as u
    from openff.toolkit import Molecule, Topology
    from openff.interchange import Interchange
    from openff.toolkit.typing.engines.smirnoff import ForceField
    from openff.toolkit.typing.engines.smirnoff.parameters import NAGLChargesHandler
    smiA,rhoA,mwA=SPEC[specA]; smiB,rhoB,mwB=SPEC[specB]
    ff=ForceField(FF)
    try: ff.deregister_parameter_handler("ToolkitAM1BCC")
    except Exception: pass
    ff.register_parameter_handler(NAGLChargesHandler(version="0.3",model_file=CM))
    mols={}
    for nm,smi in [(specA,smiA),(specB,smiB)]:
        m=Molecule.from_smiles(smi,allow_undefined_stereo=True); m.generate_conformers(n_conformers=1)
        m.assign_partial_charges(partial_charge_method=CM); mols[nm]=m
    ntot=nA+nB
    VA=nA*mwA/NA/1000.0/(rhoA*1000.0); VB=nB*mwB/NA/1000.0/(rhoB*1000.0); V=VA+VB
    edge=(V**(1/3))*1e9
    comps=[specA]*nA+[specB]*nB
    rng=np.random.default_rng(20261220); rng.shuffle(comps)
    top=Topology.from_molecules([mols[nm] for nm in comps])
    top.box_vectors=[edge,edge,edge]*u.nanometer
    side=int(math.ceil(ntot**(1/3))); sp=edge/side; pos=[]
    for i in range(side):
        for j in range(side):
            for k in range(side):
                if len(pos)>=ntot: break
                nm=comps[len(pos)]; c0=mols[nm].conformers[0].m_as("nanometer"); c0=c0-c0.mean(axis=0)
                q=rng.normal(size=4); q/=np.linalg.norm(q); w,x,y,z=q
                R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
                pos.append(c0@R.T+np.array([i,j,k])*sp+sp/2)
    pos=np.vstack(pos)*u.nanometer
    inter=Interchange.from_smirnoff(force_field=ff,topology=top)
    inter.box=[edge,edge,edge]*u.nanometer
    system=inter.to_openmm()
    cut=min(1.0,0.45*edge)
    for f in system.getForces():
        if "Nonbonded" in f.__class__.__name__:
            try:
                f.setNonbondedMethod(openmm.NonbondedForce.PME); f.setCutoffDistance(cut*u.nanometer); f.setUseDispersionCorrection(True)
            except Exception: pass
    integ=openmm.LangevinMiddleIntegrator(T*u.kelvin,1.0/u.picosecond,2.0*u.femtosecond)
    sim=app.Simulation(top.to_openmm(),system,integ,openmm.Platform.getPlatformByName(platform))
    sim.context.setPositions(pos); sim.minimizeEnergy(maxIterations=500)
    sim.context.setVelocitiesToTemperature(T*u.kelvin)
    return sim,mols,comps,edge

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--a",default="dmso"); ap.add_argument("--b",default="water")
    ap.add_argument("--n-mol",type=int,default=216); ap.add_argument("--x-a",type=float,default=0.5)
    ap.add_argument("--equil-ps",type=float,default=30.0); ap.add_argument("--prod-ps",type=float,default=80.0)
    ap.add_argument("--sample-every",type=int,default=40); ap.add_argument("--platform",default="CPU")
    args=ap.parse_args()
    nA=int(round(args.x_a*args.n_mol)); nB=args.n_mol-nA
    t0=time.time(); sim,mols,comps,edge=build_mix(args.a,args.b,nA,nB,298.15,args.platform)
    import openmm.unit as u
    # per-atom charges
    qA=np.array(mols[args.a].partial_charges.m_as("elementary_charge")); qB=np.array(mols[args.b].partial_charges.m_as("elementary_charge"))
    nAat=len(qA); nBat=len(qB)
    nap_list=[nAat if nm==args.a else nBat for nm in comps]
    starts=np.concatenate(([0],np.cumsum(nap_list)))
    q=np.concatenate([ (qA if nm==args.a else qB) for nm in comps])
    sim.step(int(args.equil_ps*500)); te=time.time()-t0
    n_prod=int(args.prod_ps*500); stride=args.sample_every
    DA=[]; DB=[]; t1=time.time()
    for s in range(n_prod):
        sim.step(1)
        if s%stride==0:
            st=sim.context.getState(getPositions=True)
            xyz=np.array(st.getPositions(asNumpy=True).value_in_unit(u.nanometer))*1e-9
            # per-molecule dipoles
            dA=np.zeros((nA,3)); dB=np.zeros((nB,3)); ia=0; ib=0
            for m,nm in enumerate(comps):
                a,b=starts[m],starts[m+1]
                d=(xyz[a:b]*q[a:b,None]).sum(axis=0)*E
                if nm==args.a: dA[ia]=d; ia+=1
                else: dB[ib]=d; ib+=1
            DA.append(dA); DB.append(dB)
    tp=time.time()-t1
    DA=np.array(DA); DB=np.array(DB); S=len(DA)
    MA=DA.sum(axis=1); MB=DB.sum(axis=1); Mtot=MA+MB
    selfA=float((DA**2).sum(axis=2).mean(axis=0).sum()); selfB=float((DB**2).sum(axis=2).mean(axis=0).sum())
    MA2=float((MA**2).sum(axis=1).mean()); MB2=float((MB**2).sum(axis=1).mean())
    crossAB=float(2*(MA*MB).sum(axis=1).mean())
    total=float((Mtot**2).sum(axis=1).mean())
    V=(edge*1e-9)**3
    eps=1+(total-float((Mtot.mean(axis=0)**2).sum()))/(3*EPS0*V*KB*298.15)
    gA=MA2/selfA; gB=MB2/selfB
    out={"schema":"uer.u11_mixture_dipole/1.0","a":args.a,"b":args.b,"nA":nA,"nB":nB,"x_a":args.x_a,
         "n_molecules":args.n_mol,"prod_ps":args.prod_ps,"n_frames":int(S),"box_edge_nm":round(edge,3),
         "self_A":selfA,"self_B":selfB,"self_total":selfA+selfB,
         "MA2":MA2,"MB2":MB2,"cross_AA":MA2-selfA,"cross_BB":MB2-selfB,"cross_AB":crossAB,"total_M2":total,
         "gA":round(gA,3),"gB":round(gB,3),
         "frac_self":round((selfA+selfB)/total,3),"frac_AA":round((MA2-selfA)/total,3),
         "frac_BB":round((MB2-selfB)/total,3),"frac_AB":round(crossAB/total,3),
         "corr_coef_MA_MB":round(float((MA*MB).sum(axis=1).mean()/np.sqrt((MA**2).sum(axis=1).mean()*(MB**2).sum(axis=1).mean())),3),
         "epsilon_same_run":round(float(eps),3),
         "timing_s":{"equil":round(time.time()-t0-te+te,1),"total":round(time.time()-t0,1)},
         "note":"single short NVT run, fixed charges, 298.15 K; not converged; descriptive only"}
    (OUT/f"U11_S23_{args.a}_{args.b}_x{args.x_a:.2f}.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(out,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())

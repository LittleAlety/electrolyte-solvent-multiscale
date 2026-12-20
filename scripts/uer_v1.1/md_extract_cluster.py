#!/usr/bin/env python3
"""U11-S30 pilot: extract a representative solvation cluster from a mixture MD.

Selects, at one equilibrated frame, the DMSO molecule with the largest number of
water H-bonds (water O-H donating to its O) and writes all molecules that have
any atom within `--cutoff` of that DMSO oxygen as an xyz cluster.
"""
from __future__ import annotations
import argparse, json, time
from pathlib import Path
import numpy as np
import md_mixture_dipole as mm

WS=Path(__file__).resolve().parents[4]
OUT=WS/"07_runs/07_液相MD/u11_mixture"

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--n-mol",type=int,default=216); ap.add_argument("--x-a",type=float,default=0.5)
    ap.add_argument("--equil-ps",type=float,default=30.0); ap.add_argument("--cutoff",type=float,default=4.5)
    ap.add_argument("--platform",default="CPU")
    a=ap.parse_args()
    nA=int(round(a.x_a*a.n_mol)); nB=a.n_mol-nA
    sim,mols,comps,edge=mm.build_mix('dmso','water',nA,nB,298.15,a.platform)
    import openmm.unit as u
    molA=mols['dmso']; molB=mols['water']
    nAat=molA.n_atoms; nBat=molB.n_atoms
    starts=np.concatenate(([0],np.cumsum([nAat if nm=='dmso' else nBat for nm in comps])))
    symA=[at.symbol for at in molA.atoms]; symB=[at.symbol for at in molB.atoms]
    syms=np.concatenate([np.array(symA if nm=='dmso' else symB) for nm in comps])
    dmso=[m for m,nm in enumerate(comps) if nm=='dmso']; wat=[m for m,nm in enumerate(comps) if nm=='water']
    sim.step(int(a.equil_ps*500))
    best=None
    for f in range(10):
        sim.step(1000)  # 2 ps apart
        st=sim.context.getState(getPositions=True)
        xyz=np.array(st.getPositions(asNumpy=True).value_in_unit(u.nanometer)).reshape(-1,3)*1e-9
        # donor H of water
        wm=np.array(wat); dH=[]; dO=[]
        for m in wm:
            for h in (1,2): dH.append(starts[m]+h)
        dH=np.array(dH); dO=np.repeat([starts[m] for m in wm],2)
        dmO=np.array([starts[m]+3 for m in dmso])  # DMSO O index 3
        DH=xyz[dH]; DO=xyz[dO]; DOA=xyz[dmO]
        dDA=np.sqrt(((DO[:,None,:]-DOA[None,:,:])**2).sum(axis=2))
        dHA=np.sqrt(((DH[:,None,:]-DOA[None,:,:])**2).sum(axis=2))
        v1=DO-DH; v2=DOA[None,:,:]-DH[:,None,:]
        cos=(v1[:,None,:]*v2).sum(axis=2)/(np.linalg.norm(v1,axis=1)[:,None]*np.linalg.norm(v2,axis=2)+1e-30)
        hb=(dDA<3.6e-10)&(dHA<2.5e-10)&(cos<-0.866)
        counts=hb.sum(axis=0)
        j=int(counts.argmax()); c0=xyz[dmO[j]]
        # molecules with any atom within cutoff of c0
        d=np.sqrt(((xyz-c0)**2).sum(axis=1))
        sel=[m for m in range(len(comps)) if d[starts[m]:starts[m+1]].min()<a.cutoff*1e-10]
        atoms=np.concatenate([np.arange(starts[m],starts[m+1]) for m in sel])
        nd=sum(1 for m in sel if comps[m]=='dmso'); nw=len(sel)-nd
        if best is None or counts[j]>best['hbonds']:
            best={'frame':f,'central_dmso_index':dmso[j],'hbonds':int(counts[j]),'n_dmso':nd,'n_water':nw,'n_atoms':int(len(atoms)),
                  'xyz':[(str(syms[i]),float(xyz[i,0]),float(xyz[i,1]),float(xyz[i,2])) for i in atoms]}
    out=OUT/"U11_S30_CLUSTER_dmso_water_x0.5.xyz"
    with open(out,'w',encoding='utf-8') as h:
        h.write(f"{best['n_atoms']}\nDMSO-water x=0.5 solvation cluster around a DMSO O (hbonds={best['hbonds']}, {best['n_dmso']} dmso + {best['n_water']} water)\n")
        for s,x,y,z in best['xyz']:
            h.write(f"{s:2s} {x*1e10:12.5f} {y*1e10:12.5f} {z*1e10:12.5f}\n")
    meta={k:v for k,v in best.items() if k!='xyz'}
    meta.update({'schema':'uer.u11_s30_cluster/1.0','cutoff_A':a.cutoff,'xyz_file':out.name,'note':'representative snapshot only; not optimised'})
    (OUT/'U11_S30_CLUSTER_dmso_water_x0.5.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(meta,indent=1))
    return 0

if __name__=="__main__":
    raise SystemExit(main())

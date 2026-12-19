#!/usr/bin/env python3
"""U11-S21 pilot: hydrogen-bond population and continuous lifetime in methanol.

Geometry criterion: donor O-H ... acceptor O with
  d(O...O) < 3.6 A, d(H...O) < 2.5 A, angle(O-H...O) > 150 deg.
Continuous lifetime = mean length of consecutive frames (dt=80 fs) where the
same (donor molecule, acceptor molecule) bond stays present.
"""
from __future__ import annotations
import argparse, json, time
from pathlib import Path
import numpy as np
import importlib.util

WS=Path(__file__).resolve().parents[4]
HERE=Path(__file__).resolve().parent
OUT=WS/"07_runs/07_液相MD/u11_dipole"
spec=importlib.util.spec_from_file_location("mdd", HERE/"md_dipole_decomposition.py")
mdd=importlib.util.module_from_spec(spec); spec.loader.exec_module(mdd)

def main() -> int:
    ap=argparse.ArgumentParser()
    ap.add_argument("--solvent",default="methanol")
    ap.add_argument("--n-mol",type=int,default=216)
    ap.add_argument("--equil-ps",type=float,default=30.0)
    ap.add_argument("--prod-ps",type=float,default=120.0)
    ap.add_argument("--sample-every",type=int,default=40)
    ap.add_argument("--platform",default="CPU")
    a=ap.parse_args()
    smi,rho,mw=mdd.DATA[a.solvent]
    sim,mol,edge=mdd.build(smi,a.n_mol,rho,mw,298.15,a.platform)
    nap=mol.n_atoms
    # locate O and its hydroxyl H in the OpenFF molecule atom ordering
    syms=[at.symbol for at in mol.atoms]
    oidx=[i for i,x in enumerate(syms) if x=="O"][0]
    hidx=None
    for b in mol.bonds:
        i1,i2=b.atom1_index,b.atom2_index
        if i1==oidx and syms[i2]=="H": hidx=i2
        if i2==oidx and syms[i1]=="H": hidx=i1
    assert hidx is not None, syms
    sim.step(int(a.equil_ps*500))
    n_prod=int(a.prod_ps*500); stride=a.sample_every
    import openmm.unit as u
    Hbond=[]; t1=time.time()
    for s in range(n_prod):
        sim.step(1)
        if s%stride==0:
            st=sim.context.getState(getPositions=True)
            xyz=np.array(st.getPositions(asNumpy=True).value_in_unit(u.nanometer))*1e-9
            xyz=xyz.reshape(a.n_mol,nap,3)
            O=xyz[:,oidx,:]; H=xyz[:,hidx,:]
            # donor i -> acceptor j
            do=O[:,None,:]-O[None,:,:]
            dOO=np.sqrt((do**2).sum(axis=2))
            dh=H[:,None,:]-O[None,:,:]
            dHO=np.sqrt((dh**2).sum(axis=2))
            v1=O[:,None,:]-H[:,None,:]     # H -> O_donor
            v2=O[None,:,:]-H[:,None,:]     # H -> O_acceptor
            cos=((v1*v2).sum(axis=2))/(np.linalg.norm(v1,axis=2)*np.linalg.norm(v2,axis=2)+1e-30)
            ang=np.degrees(np.arccos(np.clip(cos,-1,1)))
            hb=(dOO<3.6e-10)&(dHO<2.5e-10)&(ang>150)&(~np.eye(a.n_mol,dtype=bool))
            Hbond.append(hb)
    tp=time.time()-t1
    Hb=np.array(Hbond)   # (S,N,N) bool
    S=Hb.shape[0]; dt=a.sample_every*2e-3
    nb_per_mol=Hb.sum(axis=(1,2)).mean()/a.n_mol
    # continuous lifetimes: for each (i,j) compute run lengths of consecutive True
    life=[]
    for i in range(a.n_mol):
        for j in range(a.n_mol):
            if i==j: continue
            col=Hb[:,i,j]
            if not col.any(): continue
            # run lengths
            d=np.diff(np.concatenate(([0],col.astype(int),[0])))
            starts=np.where(d==1)[0]; ends=np.where(d==-1)[0]
            life += list(ends-starts)
    life=np.array(life)*dt
    out={"schema":"uer.u11_s21_hbond/1.0","solvent":a.solvent,"n_molecules":a.n_mol,"prod_ps":a.prod_ps,
         "n_frames":int(S),"dt_ps":dt,"mean_hbonds_per_molecule":round(float(nb_per_mol),3),
         "n_hbonds_per_frame_mean":round(float(Hb.sum(axis=(1,2)).mean()/2),2),
         "n_continuous_events":int(len(life)),
         "mean_continuous_lifetime_ps":round(float(life.mean()),3) if len(life) else None,
         "median_continuous_lifetime_ps":round(float(np.median(life)),3) if len(life) else None,
         "p90_continuous_lifetime_ps":round(float(np.percentile(life,90)),3) if len(life) else None,
         "note":("continuous (uninterrupted) lifetimes with 80 fs sampling; counts each (donor,acceptor) pair. "
                 "recrossing and hydrogen exchange are not disentangled; pilot only."),
         "timing_s":round(tp,1)}
    (OUT/f"U11_S21_{a.solvent}_hbond.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps(out,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())

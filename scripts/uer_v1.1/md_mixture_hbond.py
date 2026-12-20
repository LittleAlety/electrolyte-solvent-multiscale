#!/usr/bin/env python3
"""U11-S25 pilot: H-bond network in a binary mixture (donor = water O-H; acceptor = any O).

Reports per-frame counts of water-water and water-(other) H-bonds and the
distribution of water H-bond cluster sizes (union-find over water-water bonds).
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
    ap.add_argument("--a",default="dmso"); ap.add_argument("--b",default="water")
    ap.add_argument("--n-mol",type=int,default=216); ap.add_argument("--x-a",type=float,default=0.5)
    ap.add_argument("--equil-ps",type=float,default=30.0); ap.add_argument("--prod-ps",type=float,default=80.0)
    ap.add_argument("--sample-every",type=int,default=40); ap.add_argument("--platform",default="CPU")
    args=ap.parse_args()
    nA=int(round(args.x_a*args.n_mol)); nB=args.n_mol-nA
    t0=time.time(); sim,mols,comps,edge=mm.build_mix(args.a,args.b,nA,nB,298.15,args.platform)
    import openmm.unit as u
    molA=mols[args.a]; molB=mols[args.b]
    nAat=molA.n_atoms; nBat=molB.n_atoms
    nap_list=[nAat if nm==args.a else nBat for nm in comps]
    starts=np.concatenate(([0],np.cumsum(nap_list)))
    # local atom indices (0-based within molecule)
    def syms(mol): return [at.symbol for at in mol.atoms]
    sA=syms(molA); sB=syms(molB)
    def donors_and_acceptors(mol,sym,off,species):
        # O-H donors: H attached to O
        oh=[]
        for b in mol.bonds:
            i1,i2=b.atom1_index,b.atom2_index
            if sym[i1]=="O" and sym[i2]=="H": oh.append((i1,i2))
            elif sym[i2]=="O" and sym[i1]=="H": oh.append((i2,i1))
        o=[i for i,x in enumerate(sym) if x=="O"]
        return oh,o
    ohA,oA=donors_and_acceptors(molA,sA,0,args.a); ohB,oB=donors_and_acceptors(molB,sB,0,args.b)
    # build global index lists
    dH=[]; dO=[]; acc=[]; acc_mol=[]; acc_isw=[]  # global indices, mol index, acceptor-is-water flag
    wmol=[]  # indices of water molecules (b species)
    for m,nm in enumerate(comps):
        st=starts[m]
        if nm==args.b:  # water
            wmol.append(m)
            for (od,hd) in ohB:
                dH.append(st+hd); dO.append(st+od)
            for oi in oB: acc.append(st+oi); acc_mol.append(m); acc_isw.append(True)
        else:
            for oi in oA: acc.append(st+oi); acc_mol.append(m); acc_isw.append(False)
    dH=np.array(dH); dO=np.array(dO); acc=np.array(acc); acc_mol=np.array(acc_mol); acc_isw=np.array(acc_isw)
    wmol=np.array(wmol); w_index={m:i for i,m in enumerate(wmol)}
    nW=len(wmol)
    sim.step(int(args.equil_ps*500)); te=time.time()-t0
    n_prod=int(args.prod_ps*500); stride=args.sample_every
    ww=[]; wA_=[]; clusters=[]; t1=time.time()
    for s in range(n_prod):
        sim.step(1)
        if s%stride==0:
            st=sim.context.getState(getPositions=True)
            xyz=np.array(st.getPositions(asNumpy=True).value_in_unit(u.nanometer))*1e-9
            DH=xyz[dH]; DO=xyz[dO]; AC=xyz[acc]
            dDA=np.sqrt(((DO[:,None,:]-AC[None,:,:])**2).sum(axis=2))
            dHA=np.sqrt(((DH[:,None,:]-AC[None,:,:])**2).sum(axis=2))
            v1=DO-DH; v2=AC[None,:,:]-DH[:,None,:]
            cos=(v1[:,None,:]*v2).sum(axis=2)/(np.linalg.norm(v1,axis=1)[:,None]*np.linalg.norm(v2,axis=2)+1e-30)
            dm=wmol[np.arange(len(dH))//2]  # 2 donor H per water
            hb=(dDA<3.6e-10)&(dHA<2.5e-10)&(cos<-0.866)&(dm[:,None]!=acc_mol[None,:])
            isww=hb&acc_isw[None,:]
            iswA=hb&(~acc_isw[None,:])
            ww.append(int(isww.sum())); wA_.append(int(iswA.sum()))
            # water-water graph (molecule level, undirected)
            parent=list(range(nW))
            def find(x):
                while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
                return x
            ii,jj=np.where(isww)
            for a_,b_ in zip(ii,jj):
                ra=find(w_index[dm[a_]]); rb=find(w_index[acc_mol[b_]])
                if ra!=rb: parent[ra]=rb
            sizes={}
            for x in range(nW):
                r=find(x); sizes[r]=sizes.get(r,0)+1
            clusters.append([v for v in sorted(sizes.values(),reverse=True)])
    tw=time.time()-t1
    ww=np.array(ww); wA_=np.array(wA_)
    # average cluster size distribution (pairs weighted) : fraction of water molecules in clusters of size k
    from collections import Counter
    frac_by_size=Counter()
    for cl in clusters:
        for sz in cl: frac_by_size[sz]+=sz
    tot=sum(frac_by_size.values())
    dist={str(k):round(v/tot,3) for k,v in sorted(frac_by_size.items())}
    out={"schema":"uer.u11_s25_mixture_hbond/1.0","a":args.a,"b":args.b,"x_a":args.x_a,"n_mol":args.n_mol,
         "n_water":int(nW),"prod_ps":args.prod_ps,"n_frames":int(len(ww)),
         "water_water_hbonds_mean":round(float(ww.mean()),2),"water_to_other_hbonds_mean":round(float(wA_.mean()),2),
         "ww_per_water":round(float(ww.mean()/nW),3),"wA_per_water":round(float(wA_.mean()/nW),3),
         "water_cluster_size_fractions":dist,"note":"one 80 ps run; H-bond donor = water O-H, acceptor = any O; strict geometric criterion"}
    (OUT/f"U11_S25_{args.a}_{args.b}_x{args.x_a}_hbond.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({k:v for k,v in out.items() if k!='water_cluster_size_fractions'},indent=1)); print('cluster dist',dist)
    return 0

if __name__=="__main__":
    raise SystemExit(main())

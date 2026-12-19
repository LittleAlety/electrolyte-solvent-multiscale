#!/usr/bin/env python3
"""U11-S17/S18/S19/S20: distance-resolved and time-resolved dipole correlation
from the *same* type of MD trajectory used in U11-D04.

Definitions (finite periodic N=216, T=298.15 K):
  G(r) = 1 + <sum_i sum_{j!=i} mu_i.mu_j 1(r_ij <= r)> / <sum_i |mu_i|^2>
  G_cum(t) = same with r -> all pairs = g_K
  first/second shell = increments of G(r) in distance windows
  C_self(t) = <sum_i mu_i(t).mu_i(0)> / <sum_i |mu_i|^2>
  C_coll(t) = <M(t).M(0)> / <M(0)^2>
"""
from __future__ import annotations
import argparse, json, math, time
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
    ap.add_argument("--solvent",default="acetonitrile")
    ap.add_argument("--n-mol",type=int,default=216)
    ap.add_argument("--temperature",type=float,default=298.15)
    ap.add_argument("--equil-ps",type=float,default=30.0)
    ap.add_argument("--prod-ps",type=float,default=120.0)
    ap.add_argument("--sample-every",type=int,default=40,help="steps between samples (2 fs each)")
    ap.add_argument("--platform",default="CPU")
    a=ap.parse_args()
    smi,rho,mw=mdd.DATA[a.solvent]
    sim,mol,edge=mdd.build(smi,a.n_mol,rho,mw,a.temperature,a.platform)
    nap=mol.n_atoms; q=np.array(mol.partial_charges.m_as("elementary_charge")); q=np.tile(q,a.n_mol)
    sim.step(int(a.equil_ps*500))
    n_prod=int(a.prod_ps*500); stride=a.sample_every
    import openmm.unit as u
    D=[]; COM=[]
    t1=time.time()
    for s in range(n_prod):
        sim.step(1)
        if s%stride==0:
            D.append(mdd.per_mol_dipoles(sim,nap,a.n_mol,q))
            st=sim.context.getState(getPositions=True)
            xyz=np.array(st.getPositions(asNumpy=True).value_in_unit(u.nanometer))*1e-9
            COM.append(xyz.reshape(a.n_mol,nap,3).mean(axis=1))
    tp=time.time()-t1
    D=np.array(D); COM=np.array(COM)          # (S,N,3)
    S,N,_=D.shape
    L=edge*1e-9
    self_term=float((D**2).sum(axis=2).mean(axis=0).sum())
    mu2=self_term/N
    # ---- spatial G(r) ----
    nbins=100; rmax=0.8660254*L*0.999; edges=np.linspace(0,rmax,nbins+1); rc=(edges[:-1]+edges[1:])/2  # max minimum-image distance = sqrt(3)/2 L
    dot_sum=np.zeros(nbins); cnt=np.zeros(nbins)
    for s in range(S):
        x=COM[s]; d=x[:,None,:]-x[None,:,:]              # (N,N,3)
        d-=L*np.round(d/L)                                # minimum image
        r=np.sqrt((d**2).sum(axis=2))
        mu=D[s]
        dot=(mu[:,None,:]*mu[None,:,:]).sum(axis=2)      # mu_i.mu_j
        iu=np.triu_indices(N,1)
        rr=r[iu]; dd=dot[iu]
        h,_=np.histogram(rr,bins=edges)
        cnt+=h
        s_,_=np.histogram(rr,bins=edges,weights=dd)
        dot_sum+=2.0*s_                                    # ordered pairs i!=j
    # normalise per sample (mean over frames)
    bin_avg_dot=dot_sum/S
    # cumulative
    cum=np.cumsum(bin_avg_dot)/self_term
    G=1.0+cum
    # shell contributions: locate first minimum of G(r) after the first peak
    # (first shell = up to first local minimum; second shell = up to second local minimum)
    g=G
    mins=[i for i in range(1,nbins-1) if g[i]<g[i-1] and g[i]<g[i+1]]
    shell={}
    if len(mins)>=1:
        i1=mins[0]; shell["shell1_G_increment"]=float(g[i1]-g[0]); shell["shell1_r_angstrom"]=float(rc[i1]*1e10)
        i2=mins[1] if len(mins)>1 else nbins-1
        shell["shell2_G_increment"]=float(g[i2]-g[i1]); shell["shell2_r_angstrom"]=float(rc[i2]*1e10)
        shell["G_at_shell_boundaries"]=[float(g[0]),float(g[i1]),float(g[i2])]
    # ---- time correlation ----
    maxlag=min(S-1, int(20.0/(stride*2e-3)))   # up to 20 ps lag
    lag=np.arange(0,maxlag+1)
    cs=np.zeros(maxlag+1); cc=np.zeros(maxlag+1); norm=0
    M=D.sum(axis=1)
    for t in range(0,S-maxlag, max(1,(S-maxlag)//200)):
        # average over starting times
        pass
    # FFT-based
    def acf(x):
        x=x-x.mean(axis=0,keepdims=True)
        n=len(x); f=np.fft.rfft(x,n=2*n,axis=0); ac=np.fft.irfft(f*np.conj(f),axis=0)[:n].real
        return ac.mean(axis=1)
    # self: sum_i <mu_i(t).mu_i(0)> -> use per-molecule average then sum
    self_ac=np.zeros(maxlag+1); 
    Ssum=0
    for i in range(N):
        self_ac+=acf(D[:,i,:])[:maxlag+1]
    coll_ac=acf(M)[:maxlag+1] if M.ndim==2 else None
    dt=stride*2e-3  # ps
    C_self=self_ac/self_ac[0]; C_coll=coll_ac/coll_ac[0]
    # tau integral (up to first zero or to maxlag)
    def tau(C):
        idx=np.where(C<=0)[0]
        n=idx[0] if len(idx) else len(C)
        f=(getattr(np,"trapezoid",None) or np.trapz)
        return float(f(C[:n],dx=dt)) if n>1 else float("nan")
    doc={"schema":"uer.u11_spatial_time_dipole/1.0","solvent":a.solvent,"n_molecules":a.n_mol,
      "temperature_K":a.temperature,"equil_ps":a.equil_ps,"prod_ps":a.prod_ps,
      "n_samples":int(S),"sample_dt_ps":dt,"box_edge_nm":round(edge,3),
      "kirkwood_g":round(self_term and ( (D.sum(axis=1)**2).sum(axis=1).mean()/self_term),3),
      "G_r":{"r_angstrom":[round(float(x*1e10),3) for x in rc],"G":[round(float(x),4) for x in G]},
      "shell":shell,
      "time":{"lag_ps":[round(float(x*dt),3) for x in lag],"C_self":[round(float(x),4) for x in C_self],
              "C_coll":[round(float(x),4) for x in C_coll],
              "tau_self_ps":round(tau(C_self),3),"tau_coll_ps":round(tau(C_coll),3)},
      "timing_s":round(tp,1),
      "note":("finite periodic box 216 molecules, minimum-image distances, O(N^2) pairs. "
              "G(r) is a finite-size diagnostic, not the thermodynamic Kirkwood g of an infinite liquid.")}
    (OUT/f"U11_S17_{a.solvent}_spatial_time_dipole.json").write_text(json.dumps(doc,indent=2,ensure_ascii=False),encoding="utf-8")
    print(json.dumps({k:v for k,v in doc.items() if k!="G_r" and k!="time"},indent=2,ensure_ascii=False))
    print("tau_self_ps",doc["time"]["tau_self_ps"],"tau_coll_ps",doc["time"]["tau_coll_ps"])
    return 0

if __name__=="__main__":
    raise SystemExit(main())

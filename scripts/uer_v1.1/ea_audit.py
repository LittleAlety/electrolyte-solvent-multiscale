#!/usr/bin/env python3
"""EA01-EA07 audit: recompute total energies/EA signs from raw job.out, check method
consistency, environment (SMD vs gas), anion geometry/connectivity, spin contamination,
Mulliken spin (SOMO proxy). No new compute."""
from __future__ import annotations
import json, re
from pathlib import Path
import numpy as np

WS=Path(__file__).resolve().parents[4]
RES=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/results/orca_jobs"
JOBS=WS/"07_runs/06_分子间相互作用/u11_interaction_energies/orca_jobs"
EV=WS/"08_evidence/07_分子间相互作用"
H2EV=27.211386245988
FIN=re.compile(r"FINAL SINGLE POINT ENERGY\s+(-?\d+\.\d+)")
S2=re.compile(r"Expectation value of <S\*\*2>\s*:\s*([0-9.]+)")

def parse(job):
    f=RES/job/"job.out"
    if not f.exists(): return {"job":job,"exists":False}
    t=f.read_text(encoding="utf-8",errors="replace")
    e=FIN.findall(t)
    zpe=re.search(r"Zero point energy\s+\.\.\.\s+(-?\d+\.\d+)",t)
    # frequencies: last VIBRATIONAL FREQUENCIES block
    i=t.rfind("VIBRATIONAL FREQUENCIES"); fq=[]
    if i>0:
        blk=t[i:i+4000]
        fq=[float(x) for x in re.findall(r"^\s*\d+:\s+(-?\d+\.\d+)\s+cm\*\*-1",blk,re.M)]
    # charge / multiplicity / NEL
    q=re.search(r"Total Charge\s+Charge\s+\.\.\.\.\s+(-?\d+)",t)
    mult=re.search(r"Multiplicity\s+Mult\s+\.\.\.\.\s+(\d+)",t)
    nel=re.search(r"Number of Electrons\s+NEL\s+\.\.\.\.\s+(\d+)",t)
    s2=[float(x) for x in S2.findall(t)]
    # last Mulliken atomic charges and spin populations block
    blocks=[m.start() for m in re.finditer(r"MULLIKEN ATOMIC CHARGES AND SPIN POPULATIONS",t)]
    spin=[]; qat=[]
    if blocks:
        blk=t[blocks[-1]:blocks[-1]+4000]
        for line in blk.splitlines():
            m=re.match(r"^\s*(\d+)\s+([A-Za-z]+)\s*:\s*(-?\d+\.\d+)\s+(-?\d+\.\d+)\s*$",line)
            if m: qat.append(float(m.group(3))); spin.append((m.group(2),float(m.group(4))))
            elif spin and "Sum of atomic charges" in line: break
    smd=("SMD solvation module" in t) or ("SMD" in t and "CPCM" in t)
    inp=(JOBS/job/"job.inp")
    itxt=inp.read_text(encoding="utf-8",errors="replace") if inp.exists() else ""
    return {"job":job,"exists":True,"terminated":"ORCA TERMINATED NORMALLY" in t,
            "opt_converged":("THE OPTIMIZATION HAS CONVERGED" in t) or ("HURRAY" in t),
            "E_Eh":float(e[-1]) if e else None,"n_energy_prints":len(e),
            "zpe_Eh":float(zpe.group(1)) if zpe else None,"n_freq":len(fq),
            "neg_freqs":[x for x in fq if x<-0.5],"charge":int(q.group(1)) if q else None,
            "multiplicity":int(mult.group(1)) if mult else None,"nel":int(nel.group(1)) if nel else None,
            "S2_values":s2,"S2_last":s2[-1] if s2 else None,"smd_detected":smd,
            "input_method_line":next((l.strip() for l in itxt.splitlines() if l.strip().startswith("!")),"") ,
            "mulliken_spin":spin,"spin_sum":round(sum(s for _,s in spin),4) if spin else None,
            "charge_sum":round(sum(qat),4) if qat else None}

PAIRS={
 "acetonitrile":("ea_acetonitrile_neutral","ea_acetonitrile_anion"),
 "dme_r2sc":("ea_r2sc_dme_neutral","ea_r2sc_dme_anion"),
 "ec_r2sc":("ea_r2sc_ec_neutral","ea_r2sc_ec_anion"),
 "dme_high_opt":("ea_dme_neutral","ea_dme_anion"),
 "ec_high_opt":("ea_ec_neutral","ea_ec_anion"),
 "dme_high_sp":("ea_hl_sp_dme_neutral","ea_hl_sp_dme_anion"),
 "ec_high_sp":("ea_hl_sp_ec_neutral","ea_hl_sp_ec_anion"),
 "ec_tzvp":("ea_ec_tzvp_neutral","ea_ec_tzvp_anion"),
 "dmc_tzvp":("ea_dmc_tzvp_neutral","ea_dmc_tzvp_anion"),
}
out={"schema":"uer.u11_ea_audit/1.0","pairs":{},"notes":[]}
for k,(n,a) in PAIRS.items():
    pn=parse(n); pa=parse(a)
    ea=None
    if pn.get("E_Eh") and pa.get("E_Eh"):
        ea=round((pn["E_Eh"]-pa["E_Eh"])*H2EV,4)
    out["pairs"][k]={"neutral":pn,"anion":pa,"EA_eV_recomputed":ea,
        "sign_positive": (ea is not None and ea>0),
        "same_method": pn.get("input_method_line","").split("!")[-1].strip()==pa.get("input_method_line","").split("!")[-1].strip()}
# geometry connectivity check: compare xyz atom count and bond lengths
def geom(job):
    f=RES/job/"job.xyz"
    if not f.exists(): return None
    L=f.read_text(encoding="utf-8").splitlines(); n=int(L[0]); syms=[]; xyz=[]
    for l in L[2:2+n]:
        q=l.split(); syms.append(q[0]); xyz.append([float(x) for x in q[1:4]])
    xyz=np.array(xyz); return syms,xyz
def bonds(syms,xyz,scale=1.3):
    from collections import Counter
    cnt=Counter()
    for i in range(len(syms)):
        for j in range(i+1,len(syms)):
            d=np.linalg.norm(xyz[i]-xyz[j])
            # covalent radii rough
            r={"H":0.31,"C":0.76,"N":0.71,"O":0.66,"F":0.57}.get(syms[i],0.8)+{"H":0.31,"C":0.76,"N":0.71,"O":0.66,"F":0.57}.get(syms[j],0.8)
            if d<r*scale: cnt[(syms[i],syms[j],i,j)]=round(d,3)
    return cnt
geo={}
for k,(n,a) in PAIRS.items():
    gn=geom(n); ga=geom(a)
    if gn and ga:
        bn=bonds(*gn); ba=bonds(*ga)
        # bond count comparison (ignore H-bond distances by using 1.25 scale)
        geo[k]={"n_atoms_neutral":len(gn[0]),"n_atoms_anion":len(ga[0]),
                "n_bonds_neutral":len(bn),"n_bonds_anion":len(ba),
                "connectivity_same":len(bn)==len(ba) and set(bn.keys())==set(ba.keys()),
                "max_bond_len_change_A":round(max(abs(ba[b]-bn[b]) for b in bn if b in ba),3) if bn and ba else None}
out["geometry"]=geo
(EV/"U11_EA_AUDIT.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
for k,v in out["pairs"].items():
    n=v["neutral"]; a=v["anion"]
    print(f"{k:16s} EA={v['EA_eV_recomputed']} same_method={v['same_method']} | N: ok={n.get('terminated')} SMD={n.get('smd_detected')} q={n.get('charge')} mult={n.get('multiplicity')} S2={n.get('S2_last')} | A: ok={a.get('terminated')} conv={a.get('opt_converged')} SMD={a.get('smd_detected')} q={a.get('charge')} mult={a.get('multiplicity')} S2={a.get('S2_last')} spin_sum={a.get('spin_sum')} negfreq={a.get('neg_freqs')}")
print("--- geometry:")
for k,v in geo.items(): print(k,v)

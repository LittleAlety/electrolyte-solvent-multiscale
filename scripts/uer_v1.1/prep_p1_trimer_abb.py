#!/usr/bin/env python3
"""P1: build a propanol + 2 formamide (ABB) trimer starting geometry (MMFF relaxation)."""
from __future__ import annotations
import sys, math
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_solvent_dimers as bd
from rdkit import Chem
from rdkit.Chem import AllChem
bd.MONOMERS["propanol"]="CCCO"
symsA,xyzA=bd.monomer_symbols_coords("propanol")
symsB,xyzB=bd.monomer_symbols_coords("formamide")
molA=bd.monomer_mol_best("propanol")[0]; molB=bd.monomer_mol_best("formamide")[0]
base=Chem.CombineMols(Chem.CombineMols(molA,molB),molB)
Chem.GetSymmSSSR(base); Chem.SanitizeMol(base)
nA=len(symsA); nB=len(symsB); n=nA+2*nB
syms=list(symsA)+list(symsB)*2
best=None
rng=np.random.default_rng(20261221)
for trial in range(200):
    R1=bd.rotation_matrix(rng.normal(size=3),rng.uniform(0,2*math.pi))
    d1=rng.uniform(2.8,5.0); u1=rng.normal(size=3); u1/=np.linalg.norm(u1)
    xB=xyzB@R1.T+u1*d1
    R2=bd.rotation_matrix(rng.normal(size=3),rng.uniform(0,2*math.pi))
    d2=rng.uniform(2.8,5.5); u2=rng.normal(size=3); u2/=np.linalg.norm(u2)
    xC=xyzB@R2.T+u2*d2
    coords=np.vstack([xyzA,xB,xC])
    dmin=min(np.sqrt(((coords[:nA,None,:]-coords[None,nA:,:])**2).sum(-1)).min(),
             np.sqrt(((coords[nA:nA+nB,None,:]-coords[None,nA+nB:,:])**2).sum(-1)).min())
    if dmin<1.5: continue
    mol=Chem.Mol(base); conf=Chem.Conformer(n)
    for i,p in enumerate(coords): conf.SetAtomPosition(i,[float(p[0]),float(p[1]),float(p[2])])
    mol.RemoveAllConformers(); mol.AddConformer(conf,assignId=True)
    props=AllChem.MMFFGetMoleculeProperties(mol)
    if props is None: continue
    ff=AllChem.MMFFGetMoleculeForceField(mol,props)
    ff.Minimize(maxIts=1000)
    e=ff.CalcEnergy()
    if best is None or e<best[0]:
        c=np.array(mol.GetConformer().GetPositions())
        best=(e,c,dmin)
e,c,dmin=best
JOBS=bd.OUT/"orca_jobs"; name="p1_trimer_abb_opt"; d=JOBS/name; d.mkdir(parents=True,exist_ok=True)
lines=[str(n),name]+[f"{s:2s} {x:14.8f} {y:14.8f} {z:14.8f}" for s,(x,y,z) in zip(syms,c)]
(d/"job.xyz").write_text("\n".join(lines)+"\n",encoding="utf-8")
(d/"job.inp").write_text("! r2SCAN-3c TightSCF Opt\n%maxcore 2000\n%pal nprocs 4 end\n* xyzfile 0 1 job.xyz\n",encoding="utf-8")
sb0=(JOBS/"tet_water_opt__0"/"run.sbatch").read_text(encoding="utf-8")
(d/"run.sbatch").write_text(sb0.replace("tet_water_opt__0",name).replace("--time=02:00:00","--time=06:00:00"),encoding="utf-8")
print("MMFF energy",round(e,2),"min dist",round(dmin,2),"atoms",n)

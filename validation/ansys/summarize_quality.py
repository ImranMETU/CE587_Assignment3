from pathlib import Path
import csv,re,numpy as np,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from independent_fea import read_mesh
root=Path(__file__).resolve().parent
out=[]
for case in ("quality2","quality4","quality8"):
    evidence=root/"evidence"/case
    with (evidence/"midspan.csv").open() as f:
        rows=[{k:float(v) for k,v in row.items()} for row in csv.DictReader(f)]
    mid=sorted((r for r in rows if abs(r["z"])<1e-9),key=lambda x:x["r"])
    radius=np.array([r["r"] for r in mid])
    st=np.array([r["hoop_pa"] for r in mid])
    strain=np.array([r["hoop_strain"] for r in mid])
    stress_avg=np.trapezoid(st,radius)/(radius[-1]-radius[0])
    strain_avg=np.trapezoid(strain,radius)/(radius[-1]-radius[0])
    maxend=float((evidence/"peak.txt").read_text())
    text=(evidence/"postprocess.out").read_text(errors="replace")
    m=re.search(r"VALUE\s+[-+0-9.E]+\s*([-+]\d+\.\d+E[+-]\d+)",text)
    assert m
    reaction=float(m.group(1))
    thrust=3.5e6*np.pi*(25/(8*np.pi))
    points,cells,edges=read_mesh(root/case/"vessel.inp")
    aspect=[]
    for c in cells:
        p=points[c]
        lengths=np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1)
        aspect.append(max(lengths)/min(lengths))
    log=(evidence/"solve.out").read_text(errors="replace")
    assert re.search(r"NUMBER OF ERROR\s+MESSAGES ENCOUNTERED=\s+0",log)
    assert (evidence/"file.rst").stat().st_size>0
    out.append([case,len(points),len(cells),max(aspect),stress_avg/1e6,strain_avg,maxend/1e6,thrust,reaction,abs(thrust+reaction)/thrust])
with (root/"mechanical_quality_comparison.csv").open("w",newline="") as f:
    w=csv.writer(f);w.writerow(["case","nodes","elements","max_edge_ratio","mid_hoop_MPa","mid_hoop_strain","end_max_nodal_hoop_MPa","pressure_thrust_N","support_reaction_N","relative_balance"]);w.writerows(out)
for row in out: print(row)



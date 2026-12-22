"""Build a structured axisymmetric MAPDL model of the upper half vessel."""
from pathlib import Path
from math import pi, sqrt, ceil
import argparse

def build(radius, wall, layers):
    a, b = radius - wall / 2, radius + wall / 2
    # Midspan y=0, wetted cap face y=4 m, outer cap face y=4.03 m.
    near = [.24, .16, .10, .06, .035, .02, .01, .005, .0025]
    distances = [4 - i * .25 / layers for i in range(16 * layers)]
    distances = [d for d in distances if d > .25] + [d for d in near for _ in [0]]
    coarse_y = sorted({0,4,*[4-d for d in distances]})
    ys = [coarse_y[0]]
    for x0,x1 in zip(coarse_y,coarse_y[1:]):
        n = max(1, ceil((x1-x0)/(.05/layers)))
        ys.extend(x0+(x1-x0)*i/n for i in range(1,n+1))
    jcap=len(ys)-1
    ys += [4+.03*i/layers for i in range(1,layers+1)]
    radial_core=[a*i/(20*layers) for i in range(20*layers+1)]

    radii=radial_core+[a+wall*i/layers for i in range(1,layers+1)]
    iinner=len(radial_core)-1
    nodes={}
    lines=["/BATCH","/PREP7","/TITLE, CE587 closed-end half vessel SI","ET,1,PLANE182","KEYOPT,1,3,1","MP,EX,1,2.1e11","MP,PRXY,1,0.3","MP,DENS,1,7850"]
    for j,y in enumerate(ys):
        for i in range(iinner if j<jcap else 0,len(radii)):
            node=len(nodes)+1
            nodes[i,j]=node
            lines.append("N,%d,%.16g,%.16g" % (node,radii[i],y))
            if j==0: lines.append(f"D,{node},UY,0")
            if i==0: lines.append(f"D,{node},UX,0")
    loads=[]
    element=0
    for j in range(len(ys)-1):
        for i in range(iinner if j<jcap else 0,len(radii)-1):
            element+=1
            corners=[nodes[i,j],nodes[i+1,j],nodes[i+1,j+1],nodes[i,j+1]]
            lines.append(f"EN,{element},"+",".join(map(str,corners)))
            if j<jcap and i==iinner: loads.append(f"SFE,{element},4,PRES,,3.5e6")
            if j==jcap and i<iinner: loads.append(f"SFE,{element},1,PRES,,3.5e6")
    lines+=loads+[
        "SAVE","FINISH","/SOLU","ANTYPE,STATIC","NLGEOM,OFF","OUTRES,ALL,ALL","SOLVE","FINISH",
        "/POST1","SET,LAST","ALLSEL,ALL","PRRSOL","*GET,NN,NODE,0,COUNT",
        "*CFOPEN,nodal,csv","*VWRITE","('node,r,z,hoop_pa,hoop_strain')",
        "*DO,ID,1,NN","*GET,XV,NODE,ID,LOC,X","*GET,YV,NODE,ID,LOC,Y",
        "*GET,SV,NODE,ID,S,Z","*GET,EV,NODE,ID,EPEL,Z","*VWRITE,ID,XV,YV,SV,EV",
        "(F10.0,4(',',E23.15))","*ENDDO","*CFCLOS",
        "/SHOW,PNG","/EDGE,1,1","/TITLE, Hoop stress [Pa]","PLNSOL,S,Z","/SHOW,CLOSE","FINISH",
    ]
    return "\n".join(lines)+"\n"

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("directory",type=Path)
    parser.add_argument("--layers",default=2,type=int)
    parser.add_argument("--thickness-factor",default=1.,type=float)
    args=parser.parse_args()
    args.directory.mkdir(parents=True,exist_ok=True)
    R=sqrt(25/(8*pi))/(1-1/120)
    (args.directory/"vessel.inp").write_text(build(R,R/60*args.thickness_factor,args.layers),encoding="ascii")



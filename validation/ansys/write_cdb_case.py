from pathlib import Path
import sys
p=Path(__file__).parent/sys.argv[1]
lines=(p/"vessel.inp").read_text().splitlines()
nodes=[(int(a),float(x),float(y)) for a,x,y in (ln[2:].split(",") for ln in lines if ln.startswith("N,"))]
elements=[list(map(int,ln[3:].split(","))) for ln in lines if ln.startswith("EN,")]
buf=["/PREP7","ET,1,182","KEYOPT,1,3,1","MP,EX,1,2.1e11","MP,PRXY,1,0.3","MP,DENS,1,7850",
     "NBLOCK,6,SOLID,%d,%d"%(len(nodes),len(nodes)),"(3i9,6e21.13e3)"]
for n,x,y in nodes: buf.append(f"{n:9d}{0:9d}{0:9d}{x:21.13E}{y:21.13E}{0.:21.13E}")
buf+=["N,R5.3,LOC,       -1,","EBLOCK,19,SOLID,%d,%d"%(len(elements),len(elements)),"(19i9)"]
for e,*ns in elements:
    buf.append("".join(f"{v:9d}" for v in [1,1,1,1,0,0,0,0,4,0,e,*ns]))
buf+=["       -1","FINISH"]
(p/"mesh.cdb").write_text("\n".join(buf)+"\n",encoding="ascii")



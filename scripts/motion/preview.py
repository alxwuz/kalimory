"""Key poses side by side as the app draws them (needs Pillow): preview.py out.png step.id|chain ... [--frames N] [--big]"""
import re
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
import rig, draw
from specs import load
KT=Path(__file__).resolve().parents[2]/"app/src/main/java/io/github/gonbei774/calisthenicsmemory/data/catalogue/Catalogue.kt"
names=lambda x:[y.strip().replace("Muscle.","").replace("_"," ").lower() for y in x.split(",") if y.strip()]
MUSCLES={i:{**{k:.4 for k in names(b)},**{k:1 for k in names(a)}} for i,a,b in re.findall(r'CatalogueStep\(\s*"([\w.]+)".*?primaryMuscles = setOf\((.*?)\), secondaryMuscles = (?:setOf\((.*?)\)|emptySet)',open(KT).read(),re.S)}
def main():
    a=sys.argv[1:]; n=0; size=(270,240)
    if "--frames" in a: k=a.index("--frames"); n=int(a[k+1]); del a[k:k+2]
    if "--big" in a: a.remove("--big"); size=(520,460)
    out,*want=a; specs=load(); cells=[]
    for i,m in specs.items():
        if i not in want and i.split(".")[0] not in want: continue
        for l in rig.problems(i,m): print(l)
        d=rig.duration(m); mom=[rig.at(m,d*k/24) for k in range(24)] if d else [rig.solve(m["poses"][0],m)]
        js=[rig.at(m,d*k/n) for k in range(n)] if n and d else [rig.solve(p,m) for p in rig.key_poses(m)]
        for k,j in enumerate(js): cells.append(draw.picture(m,j,mom,MUSCLES.get(i,{}),size,title=f"{i} {k+1}/{len(js)}"))
    cols=max(1,1620//size[0]); sh=Image.new("RGB",(size[0]*cols,size[1]*((len(cells)+cols-1)//cols)),"white")
    for k,c in enumerate(cells): sh.paste(c,(size[0]*(k%cols),size[1]*(k//cols)))
    sh.save(out); print(len(cells),"cells",sh.size)
main()

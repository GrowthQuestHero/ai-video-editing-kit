import os;KIT=os.environ.get('KIT',os.path.expanduser('~/k'))   # where 3D_TEMPLATES was copied to
import sys;sys.path.insert(0,KIT+'/engine');import fast3d as F
from pathlib import Path
EP=Path(__file__).resolve().parent;tl=F.load(EP,'timeline.json');E=[t for t,_ in tl['shots'][1:]]+[tl['end']]
want=sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else None;ks=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [.6]
P=[]
for (t,n),b in zip(tl['shots'],E):
    if want and n not in want: continue
    for k in ks: q=t+(b-t)*k;P.append((q,f'{n}_{int(k*100)}.jpg',f'{n} {q:.2f}'))
F.render(EP,[dict(id=i,t=q,fast=1) for q,i,_ in P],EP/'look',(540,960),quiet=True);F.sheet([(EP/'look'/i,l) for _,i,l in P if (EP/'look'/i).exists()],EP/'sheet.jpg',270 if len(P)>7 else 380,7)

import os;KIT=os.environ.get('KIT',os.path.expanduser('~/k'))   # where 3D_TEMPLATES was copied to
import sys;sys.path.insert(0,KIT+'/engine');import fast3d as F,shutil,time
from pathlib import Path
EP=Path(__file__).resolve().parent;tl=F.load(EP,'timeline.json');n=int(round(tl['end']*15));D=EP/'pre';shutil.rmtree(D,ignore_errors=True);t0=time.time()
F.render(EP,[dict(id=f'{i:05d}.jpg',t=min(i/15+1e-4,tl['end']-1/30),fast=1) for i in range(n)],D,(540,960));F.encode(EP,'pre/%05d.jpg',15,'preview_540p.mp4',(540,960),23);F.glitch(EP,D,tl,15,'%05d.jpg');print(time.time()-t0)

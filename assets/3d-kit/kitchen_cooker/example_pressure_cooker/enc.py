import os;KIT=os.environ.get('KIT',os.path.expanduser('~/k'))   # where 3D_TEMPLATES was copied to
import sys;sys.path.insert(0,KIT+'/engine');import fast3d as F,time
from pathlib import Path
EP=Path(__file__).resolve().parent;tl=F.load(EP,'timeline.json');n=int(round(tl['end']*30));miss=[i for i in range(n) if not (EP/f'frames/{i:06d}.jpg').exists()]
print('missing',miss[:5]);t=time.time()
if not miss: F.glitch(EP,EP/'frames',tl,30,'%06d.jpg');F.encode(EP,'frames/%06d.jpg',30,'out.mp4',(1080,1920));print('encoded',round(time.time()-t),'s')

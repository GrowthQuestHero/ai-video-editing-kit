"""Final pictures, 1080x1920 at 30 fps. Pictures that already exist are kept, so it can be started again."""
import os;KIT=os.environ.get('KIT',os.path.expanduser('~/k'))   # where 3D_TEMPLATES was copied to
import sys;sys.path.insert(0,KIT+'/engine');import fast3d as F,time
from pathlib import Path
EP=Path(__file__).resolve().parent;tl=F.load(EP,'timeline.json');n=int(round(tl['end']*30));D=EP/'frames';D.mkdir(exist_ok=True);t0=time.time()
todo=[dict(id=f'{i:06d}.jpg',t=i/30+1e-4) for i in range(n) if not (D/f'{i:06d}.jpg').exists()]
print(n,'pictures,',len(todo),'to do',flush=True)
if todo: F.render(EP,todo,D,(1080,1920))
print('done in',round(time.time()-t0),'s',flush=True)

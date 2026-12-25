import os;KIT=os.environ.get('KIT',os.path.expanduser('~/k'))   # where 3D_TEMPLATES was copied to
import sys;sys.path.insert(0,KIT+'/engine');import fast3d as F,subprocess
from pathlib import Path
EP=Path(__file__).resolve().parent;f,ts,out,w,cols=sys.argv[1],[float(x) for x in sys.argv[2].split(',')],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]);P=[]
(EP/'sh').mkdir(exist_ok=True)
for i,t in enumerate(ts): subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{t:.3f}','-i',f,'-frames:v','1',f'sh/{out}_{i:02d}.png'],check=True);P.append((EP/f'sh/{out}_{i:02d}.png',f'{t:.2f}'))
F.sheet(P,EP/f'{out}.jpg',w,cols)

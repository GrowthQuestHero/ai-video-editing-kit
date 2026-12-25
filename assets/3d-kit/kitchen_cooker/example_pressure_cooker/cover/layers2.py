import os;KIT=os.environ.get('KIT',os.path.expanduser('~/k'))   # where 3D_TEMPLATES was copied to
import sys;sys.path.insert(0,KIT+'/engine');import fast3d as F,json
from pathlib import Path
EP=Path(__file__).resolve().parent;o=json.loads((EP/'params.json').read_text())
m=F.render(EP,[dict(id='man.png',cover='man',**o),dict(id='cook.png',cover='cook',**o),dict(id='bg.jpg',cover='bg',**o),dict(id='arrow.png',cover='arrow',ang=1.0,size=.60)],EP/'out',(2160,3840),workers=2,quiet=True)
(EP/'out/meta.json').write_text(json.dumps(m));print(m)

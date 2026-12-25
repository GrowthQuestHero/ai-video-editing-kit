import sys,os,time,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,addon_utils
from mathutils import Vector,Matrix,Euler
from body import build
from ex import EX
import ob
addon_utils.enable('cycles')
def rend(name,qs,out,px=480,spp=20,ar=1.):
    os.makedirs(out,exist_ok=True)
    for fi,q in qs:
        bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;R=sc.render;R.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=spp
        try:sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
        except Exception as e:print('no denoiser',e)
        sc.cycles.max_bounces=4;R.film_transparent=True;R.resolution_x=int(px*ar);R.resolution_y=px;sc.view_settings.view_transform='Standard';R.image_settings.color_mode='RGBA';R.threads_mode='FIXED';R.threads=int(os.environ.get('TH','2'))
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.9,.93,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.30
        if name in ob.OB:figs,gear=[],[];cam=dict(at=(0,0,0),yaw=0);cam.update(ob.OB[name](q))
        else:figs,gear,cam=EX[name](q)
        def mat(c,m,ro,key=[0]):
            M=bpy.data.materials.new('m');M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Metallic'].default_value=m;b.inputs['Roughness'].default_value=ro;return M
        for j,hl,kw in figs:
            v,f,c,g=build(j,hl,**kw);me=bpy.data.meshes.new('b');me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel());me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32))
            me.update(calc_edges=True);me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
            a=me.attributes.new('col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype(np.float32).ravel());a=me.attributes.new('glow','FLOAT','POINT');a.data.foreach_set('value',g)
            o=bpy.data.objects.new('b',me);sc.collection.objects.link(o);M=mat((1,1,1),0,.42);nt=M.node_tree;b=nt.nodes['Principled BSDF'];A=nt.nodes.new('ShaderNodeAttribute');A.attribute_name='col';G=nt.nodes.new('ShaderNodeAttribute');G.attribute_name='glow';X=nt.nodes.new('ShaderNodeMix');X.data_type='RGBA'
            nt.links.new(G.outputs['Fac'],X.inputs['Factor']);nt.links.new(A.outputs['Color'],X.inputs['A']);X.inputs['B'].default_value=(1.,.20,.0,1);nt.links.new(X.outputs['Result'],b.inputs['Base Color'])
            b.inputs['Emission Color'].default_value=(1.,.22,.0,1);mu=nt.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=.50;nt.links.new(G.outputs['Fac'],mu.inputs[0]);nt.links.new(mu.outputs[0],b.inputs['Emission Strength']);me.materials.append(M)
        for j,hl,kw in figs:                    # eyes, and a smile for the friendly ones
            H_=j['H'];ey=mat((.01,.01,.012),0,.15)
            for s in(-1,1):
                bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=1,location=Vector(j['hd']+s*.036*H_[0]+.103*H_[1]+.004*H_[2]));o=bpy.context.object;o.scale=(.0135,.011,.019);o.rotation_euler=Matrix([[H_[c][r] for c in(0,1,2)] for r in range(3)]).to_euler();o.data.materials.append(ey)
                for p in o.data.polygons:p.use_smooth=True
            if cam.get('smile'):
                c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=.0065;c.bevel_resolution=6;c.use_fill_caps=True;sp=c.splines.new('NURBS');P_=[(-.040,-.040,.092),(-.022,-.060,.094),(0,-.066,.096),(.022,-.060,.094),(.040,-.040,.092)];sp.points.add(4)
                for i,(a,b,d) in enumerate(P_):sp.points[i].co=(*(j['hd']+a*H_[0]+b*H_[2]+d*H_[1]),1)
                sp.use_endpoint_u=True;sp.order_u=4;o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);c.materials.append(ey)
        for g in gear:
            if g[0]=='cyl':
                _,a,b,r,c,m,ro=g;d=Vector(b-a);bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=d.length,location=Vector((a+b)/2));o=bpy.context.object;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();bv=o.modifiers.new('b','BEVEL');bv.width=min(r*.22,.02);bv.segments=3;bv.limit_method='ANGLE'
            elif g[0]=='box':
                _,ce,s,c,rot,m,ro,bev=g;bpy.ops.mesh.primitive_cube_add(size=1,location=Vector(ce));o=bpy.context.object;o.scale=s
                yw=np.radians(rot[2]);Rz=Matrix.Rotation(yw,3,'Z');Rx=Matrix.Rotation(np.radians(rot[0]),3,'X') if rot[0] else Matrix.Identity(3);Ry=Matrix.Rotation(np.radians(rot[1]),3,'Y');o.rotation_euler=(Rz@Rx@Ry).to_euler()
                bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);bv=o.modifiers.new('b','BEVEL');bv.width=min(bev,min(s)*.4);bv.segments=4
            else:_,ce,r,c,m,ro=g;bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=r,location=Vector(ce));o=bpy.context.object
            o.data.materials.append(mat(c,m,ro))
            for p in o.data.polygons:p.use_smooth=True
            if g[0]!='sph':
                wn=o.modifiers.new('wn','WEIGHTED_NORMAL')
        at=Vector(cam['at']);h=cam['h'];ya,el=np.radians(cam['yaw']),np.radians(cam['el']);cd=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cd);sc.collection.objects.link(co);sc.camera=co;cd.sensor_fit='VERTICAL';cd.sensor_height=24;cd.lens=62;D=h*float(os.environ.get('HS','1'))/2/np.tan(np.arctan(12/62))
        dirv=Vector((np.sin(ya)*np.cos(el),-np.cos(ya)*np.cos(el),np.sin(el)));co.location=at+dirv*D;co.rotation_euler=(-dirv).to_track_quat('-Z','Y').to_euler()
        rt=Vector((np.cos(ya),np.sin(ya),0))
        for v_,e,s,c in ((dirv*2.2-rt*2.2+Vector((0,0,2.4)),118,1.4,(1,.97,.92)),(dirv*2.4+rt*2.6+Vector((0,0,.4)),38,2.2,(.80,.88,1)),(-dirv*2.2+rt*1.6+Vector((0,0,2.2)),230,1.1,(1,.78,.40)),(-dirv*2.0-rt*2.2+Vector((0,0,1.0)),130,1.1,(1,.86,.6))):
            l=bpy.data.lights.new('l','AREA');l.energy=e*(h/2)**2;l.size=s*h/2;l.color=c;L=bpy.data.objects.new('l',l);L.location=at+v_*(h/2);L.rotation_euler=(at-L.location).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(L)
        R.filepath=f'{out}/{fi:03d}.png';bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    n=sys.argv[1];out=sys.argv[2];px=int(sys.argv[3]);spp=int(sys.argv[4]);qs=[float(x) for x in sys.argv[5].split(',')];s0=int(sys.argv[7]) if len(sys.argv)>7 else 0;t=time.time();rend(n,[(s0+i,q) for i,q in enumerate(qs)],out,px,spp,float(sys.argv[6]) if len(sys.argv)>6 else 1.);print(n,len(qs),'frames',round(time.time()-t,1),'s')

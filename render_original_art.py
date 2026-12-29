import bpy, math, random
from mathutils import Vector
from math import sin,cos,pi
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version[0]>=4 else 'BLENDER_EEVEE'
scene.render.resolution_x=1600; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
scene.world.color=(0.16,0.16,0.16)
scene.view_settings.view_transform='AgX' if bpy.app.version[0]>=4 else 'Filmic'
def mat(name,col,metal,rough):
 m=bpy.data.materials.new(name);m.diffuse_color=(*col,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*col,1);n.inputs['Metallic'].default_value=metal;n.inputs['Roughness'].default_value=rough;return m
silver=mat('Satin aluminium',(.42,.42,.42),.86,.3)
node=silver.node_tree.nodes;links=silver.node_tree.links;n=node.get('Principled BSDF');tex=node.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=180;tex.inputs['Detail'].default_value=2; bump=node.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.015;links.new(tex.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],n.inputs['Normal'])
dark=mat('Graphite',(.055,.055,.055),.72,.34)
def ribbon(name,offset,width,thick,material,shift=0):
 # Sculpted interweaving Möbius-inspired band with superelliptic, tensioned shape.
 N=300;verts=[];faces=[]
 for i in range(N):
  t=2*pi*i/N
  R=2.13+0.28*cos(3*t+offset)
  x=R*cos(t);y=R*sin(t);z=.78*sin(2*t+offset)+.28*cos(t+offset)
  q=.78*sin(t*2+offset)+1.13*t/1.0
  rv=Vector((cos(t),sin(t),0))
  v=rv*cos(q)+Vector((0,0,1))*sin(q)
  w=rv*(-sin(q))+Vector((0,0,1))*cos(q)
  C=Vector((x,y,z+shift))
  for u,vv in [(-1,-1),(1,-1),(1,1),(-1,1)]:
   p=C+v*(u*width/2)+w*(vv*thick/2);verts.append(tuple(p))
 for i in range(N-1):
  for k in range(4):
   faces.append((i*4+k,i*4+(k+1)%4,(i+1)*4+(k+1)%4,(i+1)*4+k))
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
 o=bpy.data.objects.new(name,mesh);scene.collection.objects.link(o);o.data.materials.append(material)
 bevel=o.modifiers.new('Soft edges','BEVEL');bevel.width=.07;bevel.segments=4
 o.modifiers.new('Normals','WEIGHTED_NORMAL')
 for poly in o.data.polygons:poly.use_smooth=True
 o.rotation_euler=(math.radians(25),math.radians(-16),math.radians(10))
 o.location=(.55,.25,.1)
 return o
ribbon('Silver ribbon',0,1.4,.16,silver)
ribbon('Graphite ribbon',1.35,1.06,.24,dark,.17)
# steel ribs on the silver surface, fine lines built separately as curves
for j in range(0,11):
 cu=bpy.data.curves.new('engraving','CURVE');cu.dimensions='3D';cu.bevel_depth=.009;cu.bevel_resolution=1
 sp=cu.splines.new('POLY');N=250;sp.points.add(N-1)
 k=(j-5)/5*.6
 for i in range(N):
  t=2*pi*i/N;R=2.13+.28*cos(3*t);q=.78*sin(t*2)+1.13*t
  rv=Vector((cos(t),sin(t),0));v=rv*cos(q)+Vector((0,0,1))*sin(q);w=rv*(-sin(q))+Vector((0,0,1))*cos(q)
  C=Vector((R*cos(t),R*sin(t),.78*sin(2*t)+.28*cos(t)));p=C+v*k+w*.087
  sp.points[i].co=(*p,1)
 o=bpy.data.objects.new('Fine ridges',cu);scene.collection.objects.link(o);o.data.materials.append(dark);o.rotation_euler=(math.radians(25),math.radians(-16),math.radians(10));o.location=(.55,.25,.1)
floor=mat('Dark backdrop',(.032,.032,.032),.05,.57)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-2.8));bpy.context.object.data.materials.append(floor)
def target(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,p,power,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;target(o,p)
area('Key',(0,-4,6),(0,0,0),1550,5)
area('Rim',(4,2,3),(0,0,0),2400,4)
area('Soft fill',(-5,1,2),(0,0,0),1000,3.5)
area('Strip',(2,-1,-.6),(0,0,0),420,2)
bpy.ops.object.camera_add(location=(6.9,-9.2,5.4));cam=bpy.context.object;target(cam,(.15,.18,.1));cam.data.type='ORTHO';cam.data.ortho_scale=7.65;scene.camera=cam
scene.render.filepath='/workspace/scratch/b21a3ed622de/utkarsh_portfolio_site/dist/assets/hero-render.png'
bpy.ops.render.render(write_still=True)

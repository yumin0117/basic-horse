from pathlib import Path
import bpy, math, random, json, bmesh
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'public'/'assets'; OUT.mkdir(parents=True,exist_ok=True)
random.seed(22)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(ROOT/'assets'/'Horse.glb'))
source=bpy.context.selected_objects[0]
bpy.context.view_layer.objects.active=source
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.01);bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
sub=source.modifiers.new('Anatomy smoothing','SUBSURF');sub.levels=2;sub.render_levels=2
# Sample the complete morph-driven gallop after welding the original seam vertices.
poses=[];mesh=None
for i in range(25):
    sample_frame=i*36/24
    scene.frame_set(int(sample_frame),subframe=sample_frame%1)
    obj=source.evaluated_get(bpy.context.evaluated_depsgraph_get())
    ev=obj.to_mesh()
    poses.append([v.co*.015 for v in ev.vertices])
    if mesh is None:
        mesh=bpy.data.meshes.new('Racehorse surface');mesh.from_pydata(poses[0],[],[list(p.vertices) for p in ev.polygons]);mesh.update()
    obj.to_mesh_clear()

# The upstream mesh includes a horizontal tail. Retract only its narrow upper
# tail region so it sits inside the replacement tail instead of creating two tails.
rest=poses[0]
tail_root=min(range(len(rest)),key=lambda i:(rest[i]-Vector((0,1.48,2.06))).length_squared)
tail_weights=[]
for p in rest:
    w=max(0,min(1,(p.y-1.48)/.18))*max(0,min(1,(p.z-1.85)/.12))
    tail_weights.append(w if abs(p.x)<.24 else 0)
for pose in poses:
    root=pose[tail_root].copy()
    for i,w in enumerate(tail_weights):
        if w:
            delta=pose[i]-root
            target=root+Vector((delta.x*.15,delta.y*.025,delta.z*.15))
            pose[i]=pose[i].lerp(target,w)
for vertex,co in zip(mesh.vertices,poses[0]):vertex.co=co
mesh.update()
poses[-1]=[p.copy() for p in poses[0]]
assert len({tuple(p[0]) for p in poses[:24]}) > 12, 'Gallop sampling failed'
bpy.data.objects.remove(source,do_unlink=True)
horse=bpy.data.objects.new('Horse',mesh);scene.collection.objects.link(horse)
for p in mesh.polygons:p.use_smooth=True

def material(name,color,metal=0,rough=.4,emission=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Metallic'].default_value=metal;bs.inputs['Roughness'].default_value=rough
    if emission:bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=emission
    return m
coat=material('Natural black coat',(.042,.032,.025),0,.56)
horse.data.materials.append(coat)
hairmat=material('Dark mane and tail',(.012,.009,.007),0,.65)
eyeMat=material('Brown eyes',(.015,.008,.004),0,.17)

# One 0.8-second gallop, repeated without scripting or external caches.
def keys_from_poses(ob,arr):
    ob.shape_key_add(name='Basis')
    for j in range(24):
        key=ob.shape_key_add(name=f'Gallop_{j:02d}')
        for v,co in zip(key.data,arr[j]):v.co=co
        for f in range(1,26):
            key.value=1.0 if (f-1)%24==j else 0.0;key.keyframe_insert('value',frame=f)
    ad=ob.data.shape_keys.animation_data
    if ad and ad.action:
        for layer in ad.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
                        fc.modifiers.new('CYCLES')
keys_from_poses(horse,poses)

def nearest(co):return min(range(len(poses[0])),key=lambda i:(poses[0][i]-Vector(co)).length_squared)
anchors={}
for i in range(8):
    t=i/7;anchors[f'mane{i}']=nearest((0,(-80+60*t)*.015,(176-31*t)*.015))
anchors['tail']=nearest((0,1.37,2.02))
anchors['eyeL']=nearest((.14,-1.71,2.33));anchors['eyeR']=nearest((-.14,-1.71,2.33))
anchors['chest']=nearest((0,-.8,1.6))
for side in (-1,1):
    for front in (True,False):
        candidates=[i for i,p in enumerate(poses[0]) if p.x*side>.07 and ((p.y<-.25) if front else (p.y>.25)) and p.z<1.0]
        if candidates: anchors[f'hoof{side}_{front}']=min(candidates,key=lambda i:poses[0][i].z)
for key in list(anchors):
    if key.startswith('hoof'):
        pt=poses[0][anchors[key]];anchors['fetlock'+key]=nearest(pt+Vector((0,0,.28)))
for side,label in [(1,'L'),(-1,'R')]:anchors['nostril'+label]=nearest((side*.12,-1.98,1.66))
tracks={k:[[p[ix].x,p[ix].z,-p[ix].y] for p in poses] for k,ix in anchors.items()}


def animate_location(ob,key,offset=(0,0,0)):
    for f in range(25):
        ob.location=poses[f][anchors[key]]+Vector(offset);ob.keyframe_insert('location',frame=f+1)
        if key.startswith('hoof'):
            direction=poses[f][anchors['fetlock'+key]]-poses[f][anchors[key]]
            ob.rotation_mode='QUATERNION';ob.rotation_quaternion=direction.to_track_quat('Z','Y');ob.keyframe_insert('rotation_quaternion',frame=f+1)
    for layer in ob.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
                    fc.modifiers.new('CYCLES')

def uv(name,loc,scale,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o
extras=[]
for key,side in [('eyeL',1),('eyeR',-1)]:
    ob=uv('Eye '+key,(0,0,0),(.020,.025,.019),eyeMat)
    animate_location(ob,key,(side*.009,-.006,0));extras.append(ob)

def meshobj(name,verts,faces,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);scene.collection.objects.link(ob);me.materials.append(mat);return ob

exec((ROOT/'blender'/'mane.py').read_text(encoding='utf-8'))
scene.frame_start=1;scene.frame_end=25;scene.frame_set(1)
bpy.ops.object.select_all(action='DESELECT')
for ob in [horse,ho,*extras]:ob.select_set(True)
bpy.context.view_layer.objects.active=horse
bpy.ops.export_scene.gltf(filepath=str(OUT/'horse.glb'),use_selection=True,export_format='GLB',export_animations=True,export_frame_range=True,export_morph=True,export_morph_normal=True,export_force_sampling=True,export_animation_mode='SCENE',export_materials='EXPORT')
# The shared GLB contains only the horse. Studio objects are native preview helpers.
groundmat=material('Studio floor',(.28,.30,.32),0,.9)
bpy.ops.mesh.primitive_plane_add(size=200)
ground=bpy.context.object;ground.name='Studio floor';ground.data.materials.append(groundmat)
world=bpy.data.worlds.new('Neutral studio');world.use_nodes=True
next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.55,.60,.67,1)
next(n for n in world.node_tree.nodes if n.type=='BACKGROUND').inputs[1].default_value=.55;scene.world=world
for loc,power,size in [((4,-4,7),1100,6),((-4,1,5),950,5),((1,5,6),1200,5)]:
    bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size
    o.rotation_euler=(Vector((0,0,1.5))-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(6.6,-7.8,3.3));cam=bpy.context.object
cam.rotation_euler=(Vector((0,.3,1.45))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=54;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.samples=24
scene.render.resolution_x=1200;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX';scene.render.fps=50;scene.frame_end=240;scene.frame_set(9)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_distance=8.2
            area.spaces.active.region_3d.view_location=(0,0,1.5)
            area.spaces.active.region_3d.view_rotation=cam.rotation_euler.to_quaternion()
            area.spaces.active.shading.type='SOLID';area.spaces.active.shading.color_type='MATERIAL'
text=bpy.data.texts.new('README');text.write('Basic Horse | Space: play/pause | MMB: orbit\n24 morph poses, 50fps, 0.48-second looping gallop. No armature.\nHorse source: Mirada / ROME, Apache-2.0. See CREDITS.md.\nRebuild: blender --background --python blender/build_scene.py\n')
bpy.ops.object.select_all(action='DESELECT');horse.select_set(True);bpy.context.view_layer.objects.active=horse
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Basic_Horse.blend'))
if '--render-preview' in __import__('sys').argv:
    (ROOT/'renders').mkdir(exist_ok=True)
    scene.render.filepath=str(ROOT/'renders'/'Basic_Horse.png');bpy.ops.render.render(write_still=True)
print('BASIC_HORSE_COMPLETE',flush=True)

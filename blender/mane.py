# Animated natural mane and tail; no external textures or simulation cache.
# All geometry is baked into morph keys; the .blend needs no frame-change scripts.
hairverts=[];hairfaces=[];hairposes=[[] for _ in range(25)]
rng=random.Random(472)
for n in range(180):
    tail=n>=90;forelock=n<16;key='tail' if tail else f'mane{n%8}'
    seed=rng.random()*20;length=rng.uniform(1.1,1.7) if tail else rng.uniform(.35,.8);spread=rng.uniform(-.20,.20)
    base=len(hairposes[0]);radius=rng.uniform(.003,.009)
    for f in range(25):
        root=poses[f][anchors[key]];coords=[]
        for j in range(13):
            u=j/12;t=f/24*math.tau
            x=root.x+spread*(.3+u*.8)+math.sin(seed+u*7-t*2)*.06*u
            y=root.y+length*u
            z=root.z+.12*math.sin(u*math.pi)-(.85 if tail else .35)*u*u+math.cos(seed+u*10-t*3)*.07*u
            if forelock:
                y=root.y-.60*u;z=root.z-.65*u;x=root.x+spread*.5+math.sin(u*4+seed)*.05*u
            r=radius*(1-u)**.9+.00015
            for k in range(3):
                a=k*math.tau/3;coords.append((x+math.cos(a)*r,y,z+math.sin(a)*r))
        hairposes[f].extend(coords)
    for j in range(12):
        for k in range(3):hairfaces.append((base+j*3+k,base+j*3+(k+1)%3,base+(j+1)*3+(k+1)%3,base+(j+1)*3+k))
ho=meshobj('Flowing black mane and tail',hairposes[0],hairfaces,hairmat)
for p in ho.data.polygons:p.use_smooth=True
keys_from_poses(ho,hairposes)

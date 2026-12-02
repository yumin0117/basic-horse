# Broad, overlapping sculpted locks. No individual hair strands or texture cards.
# Baked morph poses keep every lock attached through the complete gallop.
hairfaces=[]
hairposes=[[] for _ in range(25)]
SIDES=10
STEPS=14

def lock(key,kind,index,side=1):
    base=len(hairposes[0])
    for f in range(25):
        phase=(f%24)/24*math.tau
        root=poses[f][anchors[key]]
        centers=[];widths=[]
        for j in range(STEPS+1):
            u=j/STEPS
            wave=math.sin(phase+index*.5-u*2)*u*u
            if kind=='mane':
                # Overlapping locks fall on BOTH sides of the crest for a complete orbit.
                center=root+Vector((side*(.025+.23*u+.018*wave),.31*u+.025*wave,-.48*u+.07*math.sin(math.pi*u)))
                width=.125*(1-.80*u**1.8)
            elif kind=='forelock':
                center=root+Vector(((index-1)*.065+.035*u,-.37*u,-.32*u+.012*wave))
                width=.09*(1-.88*u**1.5)
            else:
                spread=(index-2)*.052
                center=root+Vector((spread*(.3+u)+.045*wave,.65*u+.03*wave,-1.05*u*u+.07*math.sin(math.pi*u)))
                width=.105*(.75+.5*math.sin(math.pi*u))*(1-.88*u**3)
            centers.append(center);widths.append(width)
        for j,center in enumerate(centers):
            tangent=(centers[min(j+1,STEPS)]-centers[max(0,j-1)]).normalized()
            axis=tangent.cross(Vector((1,0,0))).normalized()
            other=tangent.cross(axis).normalized()
            u=j/STEPS
            # Closed rounded root and pointed tip, with substantial volume in between.
            cap=.16 if j in (0,STEPS) else 1
            for k in range(SIDES):
                a=k*math.tau/SIDES
                hairposes[f].append(center+axis*math.cos(a)*widths[j]*cap+other*math.sin(a)*widths[j]*.5*cap)
    for j in range(STEPS):
        for k in range(SIDES):
            hairfaces.append((base+j*SIDES+k,base+j*SIDES+(k+1)%SIDES,base+(j+1)*SIDES+(k+1)%SIDES,base+(j+1)*SIDES+k))
    hairfaces.append(tuple(base+k for k in range(SIDES-1,-1,-1)))
    hairfaces.append(tuple(base+STEPS*SIDES+k for k in range(SIDES)))

for side in (-1,1):
    for n in range(8):lock(f'mane{n}','mane',n,side)
for n in range(3):lock('mane0','forelock',n)
for n in range(5):lock('tail','tail',n)
ho=meshobj('Sculpted mane and tail clumps',hairposes[0],hairfaces,hairmat)
for p in ho.data.polygons:p.use_smooth=True
keys_from_poses(ho,hairposes)
assert len(hairposes[0])==24*(STEPS+1)*SIDES
assert all((a-b).length<1e-6 for a,b in zip(hairposes[0],hairposes[-1])), 'Hair loop must close'

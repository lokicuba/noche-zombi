# añade COLOR_0 (sombra de contacto + mugre + sangre) a un .glb sin tocar esqueleto, animaciones ni texturas
import bpy,json,struct,sys,random
import numpy as np
from mathutils import Vector,noise
from mathutils.bvhtree import BVHTree
src,dst,kind=sys.argv[1:4];b=open(src,'rb').read();jl=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+jl]);B=bytearray(b[20+jl+8:]);B=B[:J['buffers'][0]['byteLength']]
print(kind,src.split('/')[-1],J.get('extensionsUsed'))
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def acc(i):
    a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];d=np.dtype(CT[a['componentType']]);n=NC[a['type']];o=v.get('byteOffset',0)+a.get('byteOffset',0);st=v.get('byteStride',d.itemsize*n)
    x=np.ndarray((a['count'],n),d,bytes(B),o,(st,d.itemsize)).astype(float)
    if a.get('normalized'):x/=np.iinfo(d).max
    return x
par={c:i for i,n in enumerate(J['nodes']) for c in n.get('children',[])}
def world(i):
    from mathutils import Matrix,Quaternion
    M=Matrix()
    while i is not None:
        n=J['nodes'][i]
        if 'matrix' in n:m=Matrix(np.array(n['matrix']).reshape(4,4).T.tolist())
        else:
            q=n.get('rotation',[0,0,0,1]);m=Matrix.LocRotScale(n.get('translation',(0,0,0)),Quaternion((q[3],q[0],q[1],q[2])),n.get('scale',(1,1,1)))
        M=m@M;i=par.get(i)
    return np.array(M)
G={};BAT=1;HEAD=.86
for i,n in enumerate(J['nodes']):
    if 'mesh' not in n or n.get('name')=='Icosphere':continue
    for p in J['meshes'][n['mesh']]['primitives']:
        P=acc(p['attributes']['POSITION']);N=acc(p['attributes']['NORMAL']);skin='skin' in n
        if skin:
            s=J['skins'][n['skin']];IB=acc(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1);W=np.array([world(j) for j in s['joints']])@IB
            jt=acc(p['attributes']['JOINTS_0']).astype(int);w=acc(p['attributes']['WEIGHTS_0']);M=(W[jt]*w[:,:,None,None]).sum(1)
        else:M=np.repeat(world(i)[None],len(P),0)
        Q=np.einsum('nij,nj->ni',M,np.c_[P,np.ones(len(P))])[:,:3];K=np.einsum('nij,nj->ni',M[:,:3,:3],N);K/=np.linalg.norm(K,axis=1)[:,None]+1e-9
        names=[J['nodes'][j].get('name','') for j in J['skins'][n['skin']]['joints']] if skin else None
        dom=[names[a[b]] for a,b in zip(jt,w.argmax(1))] if skin else None
        G.setdefault('z' if skin else i,[]).append((p,Q,K,acc(p['indices']).astype(int).reshape(-1,3),dom,n.get('name','')))
rng=random.Random(3);dirs=[]
for k in range(40):
    z=(k+.5)/40;r=(1-z*z)**.5;a=k*2.39996;dirs.append(Vector((r*np.cos(a),r*np.sin(a),z)))
fb=lambda q,s,o=0:noise.fractal(Vector(q)*s+Vector((o,o*1.7,o*.3)),.9,2.1,4)
for grp in G.values():
    off=0;V=[];F=[]
    for _,Q,_,T,_,_ in grp:V+=Q.tolist();F+=(T+off).tolist();off+=len(Q)
    t=BVHTree.FromPolygons(V,F);A=np.array(V);lo,hi=A.min(0),A.max(0);H=hi[1]-lo[1];S=max(hi-lo);R=(.16*H if kind!='kit' else .16*S)
    for p,Q,K,T,dom,name in grp:
        # normales y sombra comunes para vértices repetidos en el mismo punto
        key=np.round(Q/S*2000).astype(int);col=np.ones((len(Q),3));cache={}
        for i in range(len(Q)):
            k=tuple(key[i]);kn=(k,tuple(np.round(K[i]*2).astype(int)))
            if kn not in cache:
                nv=Vector(K[i]);o=Vector(Q[i])+nv*S*.002;q=nv.to_track_quat('Z','Y');h=0
                for d in dirs:
                    _,_,_,ds=t.ray_cast(o,q@d,R)
                    if ds is not None:h+=1-ds/R
                cache[kn]=1-h/len(dirs)
            ao=.34+.66*cache[kn]**1.15;q=Q[i]/(H if kind!='kit' else 1);y=(Q[i][1]-lo[1])/H;c=np.array([ao]*3)
            if kind=='kit':
                gun=name in('Pistol','Shotgun','Rifle','WoodenBat_Barbed');g=fb(q,7 if gun else 2.6,3)
                gr=np.clip(.35+g*1.1-(0 if gun else y*.35),0,1)*(.45 if gun else .6);c=c*(1-gr*np.array([.55,.66,.78]))
                if not gun:
                    ru=np.clip((fb(q,4.5,9)-.12)*5,0,1)*(.55 if name not in('TrashBag_1','TrashBag_2','Couch','Pallet','Pallet_Broken') else 0);c=c*(1-ru*np.array([.35,.62,.78]))
                if name=='WoodenBat_Barbed':
                    zt=(Q[i][2]-lo[2])/(hi[2]-lo[2]);tip=max(0,(zt if BAT>0 else 1-zt)-.45)/.55;bl=np.clip((fb(q,9,5)+tip*.9-.42)*5,0,1);c=c*(1-bl*np.array([.45,.9,.92]))
            else:
                gr=np.clip(.3+fb(q,5,3)*.9,0,1)*.4+np.clip(1-y*4.5,0,1)*.45;c=c*(1-gr*np.array([.6,.68,.78]))
                b=dom[i] if dom else '';mouth=.0
                if kind=='zombi':
                    import re
                    z=.0
                    if re.match(r'(Hand|Thumb|Index|Middle|Pinky|Ring|LowerArm)',b):z=.62 if not b.startswith('LowerArm') else .28
                    elif re.match(r'(Head|Jaw|Tongue|Neck)',b):z=.38 if K[i][2]>.1 and y<HEAD else -.05
                    elif K[i][2]>0:z=.3
                    else:z=.02
                    bl=np.clip((fb(q,8,11)*1.1+z-.36)*4.5,0,1);c=c*(1-bl*np.array([.38,.93,.94]))
                else:
                    bl=np.clip((fb(q,8,21)-.33)*4,0,1)*.7;c=c*(1-bl*np.array([.4,.85,.87]))
            col[i]=c
        old=p['attributes'].get('COLOR_0')
        if old is not None:
            o=acc(old)[:,:3];print('   color previo',name,o.min(0).round(2),o.max(0).round(2));col*=o
        u=np.zeros((len(col),4),'u1');u[:,:3]=np.clip(col*255,0,255).round()
        while len(B)%4:B.append(0)
        J['bufferViews'].append({'buffer':0,'byteOffset':len(B),'byteLength':u.nbytes,'byteStride':4,'target':34962});B+=u.tobytes()
        J['accessors'].append({'bufferView':len(J['bufferViews'])-1,'componentType':5121,'normalized':True,'count':len(col),'type':'VEC3'});p['attributes']['COLOR_0']=len(J['accessors'])-1
        print('   ',name,len(Q),'media',col.mean(0).round(2))
while len(B)%4:B.append(0)
J['buffers'][0]['byteLength']=len(B);js=json.dumps(J,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
open(dst,'wb').write(struct.pack('<III',0x46546C67,2,28+len(js)+len(B))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(B),0x004E4942)+B)

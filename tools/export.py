"""Эскизы из designs.py -> свои блоки (модель + форма) и чертежи. Точность 1/16 блока."""
import math,collections,os,shutil,json,sys
import numpy as np
src=open('tools/designs.py').read().split("font=ImageFont")[0]
for a,b in(("box(x,1,z+.2,'spruce',w,h,.2)","box(x,1,z+.2,'door',w,2,.2)"),("box(4,1,D-.8,'spruce',1,2,.2)","box(4,1,D-.8,'door',1,2,.2)"),("M={","M={'door':((90,60,30),'plank'),")):
    assert a in src,a;src=src.replace(a,b)
exec(src)
NAMES="house forge tavern bakery barn sawmill mine quarry pier stable hunter carpenter tanner weaver builders healer alchemist merchant townhall watchtower barracks castle well market chapel wall".split()
TEX=dict(cobble='cobblestone',mossy='mossy_cobblestone',andesite='andesite',sbrick='stone_bricks',cracked='cracked_stone_bricks',log='dark_oak_log',spruce='spruce_planks',oak='oak_planks',dark='dark_oak_planks',
slate='deepslate_tiles',slate2='deepslate_bricks',calcite='calcite',terra='white_terracotta',brick='bricks',clay='bricks',clay2='granite',thatch='bamboo_planks',thatch2='bamboo_planks',hay='hay_block_side',bread='hay_block_top',
vroof='purpur_block',vroof2='purpur_pillar',red='red_wool',yellow='yellow_wool',blue='blue_wool',green='green_wool',purple='purple_wool',wool='white_wool',pink='pink_wool',fish='light_blue_wool',sack='brown_wool',
hide='brown_terracotta',dye='terracotta',grass='moss_block',dirt='coarse_dirt',gravel='gravel',stone='stone',stone2='tuff',coal='coal_block',ore='raw_iron_block',gold='raw_gold_block',ring='stripped_oak_log_top',
iron='polished_blackstone',potion='sea_lantern',leaves='azalea_leaves',azalea='flowering_azalea_leaves',glass='glass',lamp='shroomlight',lava='magma',water='blue_ice',door='spruce_planks',smoke='white_wool',wheat='hay_block_top',dbg='stone')
MATS=list(TEX)
assert not set(M)-set(TEX),set(M)-set(TEX)
CUT={'glass','leaves','azalea'}
pieces={}  # геометрия -> имя
def merge(v):
    """Жадно собирает воксели одного материала в коробки."""
    v=v.copy();out=[]
    while True:
        nz=np.argwhere(v>0)
        if not len(nz):return tuple(out)
        x,y,z=nz[0];m=v[x,y,z];x1,y1,z1=x+1,y+1,z+1
        while x1<16 and v[x1,y,z]==m:x1+=1
        while z1<16 and (v[x:x1,y,z1]==m).all():z1+=1
        while y1<16 and (v[x:x1,y1,z:z1]==m).all():y1+=1
        v[x:x1,y:y1,z:z1]=0;out.append((int(x),int(y),int(z),int(x1),int(y1),int(z1),MATS[m-1]))
def cells_of(boxes):
    cells=collections.defaultdict(list)
    for x0,y0,z0,x1,y1,z1,m in boxes:
        if y1<=0:continue  # это земля под эскизом
        q=[round(v*16) for v in(x0,max(y0,0),z0,x1,y1,z1)]
        for i in range(3):
            if q[i+3]<=q[i]:q[i+3]=q[i]+1
        for x in range(q[0]//16,(q[3]-1)//16+1):
            for y in range(q[1]//16,(q[4]-1)//16+1):
                for z in range(q[2]//16,(q[5]-1)//16+1):
                    c=(max(q[0]-x*16,0),max(q[1]-y*16,0),max(q[2]-z*16,0),min(q[3]-x*16,16),min(q[4]-y*16,16),min(q[5]-z*16,16))
                    cells[x,y,z].append((c,m))
    return cells
cache={}
def block_for(p,parts):
    if p[1] in(1,2) and any(m=='door' for _,m in parts):
        return 'minecraft:spruce_door[facing=north,half=%s]'%('lower' if p[1]==1 else 'upper'),None
    # мелкие детали рисуются поверх крупных
    parts=sorted(parts,key=lambda c:-(c[0][3]-c[0][0])*(c[0][4]-c[0][1])*(c[0][5]-c[0][2]))
    key=tuple(parts)
    if key not in cache:
        v=np.zeros((16,16,16),np.uint8)
        for c,m in parts:v[c[0]:c[3],c[1]:c[4],c[2]:c[5]]=MATS.index(m)+1
        if (v==v[0,0,0]).all() and MATS[v[0,0,0]-1] not in('door','grass'):
            m=MATS[v[0,0,0]-1]
            full={'log':'dark_oak_log','hay':'hay_block','bread':'hay_block','glass':'glass','water':'water','leaves':'azalea_leaves[persistent=true]','azalea':'flowering_azalea_leaves[persistent=true]','lava':'magma_block','lamp':'shroomlight','iron':'polished_blackstone','ring':'stripped_oak_wood','dye':'terracotta','grass':'moss_block'}.get(m,TEX[m])
            cache[key]=('minecraft:'+full,((0,0,0,16,16,16,m),))
        else:
            g=merge(v)
            if g not in pieces:pieces[g]='p%d'%len(pieces)
            cache[key]=('livingrealms:'+pieces[g],g)
    return cache[key]
def supported(B):
    """Убирает всё, что не соединено гранями с землёй (проверка по коробкам 1/16)."""
    flat=[(x*16+b[0],y*16+b[1],z*16+b[2],x*16+b[3],y*16+b[4],z*16+b[5],(x,y,z)) for (x,y,z),(s,g) in B.items() for b in(g or ((0,0,0,16,16,16,0),))]
    a=np.array([f[:6] for f in flat]);seen=a[:,1]<=0;front=list(np.where(seen)[0])
    while front:
        i=front.pop();o=np.minimum(a[:,3:],a[i,3:])-np.maximum(a[:,:3],a[i,:3])
        t=(o>=0).all(1)&((o>0).sum(1)>=2)&~seen;seen|=t;front+=list(np.where(t)[0])
    ok={flat[i][6] for i in np.where(seen)[0]}
    return {p:v for p,v in B.items() if p in ok},len(B)-len(ok)
res='src/main/resources';bp=res+'/data/livingrealms/blueprints'
for d in(bp,res+'/assets/livingrealms/blockstates',res+'/assets/livingrealms/models/block'):
    shutil.rmtree(d,ignore_errors=True);os.makedirs(d)
prev={}
for k,name in enumerate(NAMES):
    B={p:block_for(p,l) for p,l in cells_of(scene(k)).items()}
    B,dropped=supported(B)
    late=('door','water')
    order=sorted(B,key=lambda p:(any(w in B[p][0] for w in late),p[1],p[2],p[0]))
    open(f'{bp}/{name}.txt','w').write(''.join(f'{x} {y} {z} {B[x,y,z][0]}\n' for x,y,z in order))
    print(name,len(B),dropped,end='; ');prev[name]=B
used={s.split(':')[1] for B in prev.values() for s,g in B.values() if s.startswith('livingrealms')}
FACE=dict(down=(1,0),up=(1,16),north=(2,0),south=(2,16),west=(0,0),east=(0,16))
index=[]
for g,n in pieces.items():
    if n not in used:continue
    els=[]
    for b in g:
        m=b[6];faces={}
        for f,(axis,edge) in FACE.items():
            tex=m+'_top' if m=='log' and f in('up','down') else m
            face={'texture':'#'+tex}
            if b[axis if edge==0 else axis+3]==edge:face['cullface']=f
            faces[f]=face
        els.append({'from':list(b[:3]),'to':list(b[3:6]),'faces':faces})
    mats={b[6] for b in g}
    tex={m:'minecraft:block/'+TEX[m] for m in mats}
    if 'log' in mats:tex['log_top']='minecraft:block/dark_oak_log_top'
    tex['particle']=tex[g[0][6]]
    model={'parent':'minecraft:block/block','textures':tex,'elements':els}
    if mats&CUT:model['render_type']='minecraft:cutout'
    json.dump(model,open(f'{res}/assets/livingrealms/models/block/{n}.json','w'),separators=(',',':'))
    json.dump({'variants':{'':{'model':'livingrealms:block/'+n}}},open(f'{res}/assets/livingrealms/blockstates/{n}.json','w'),separators=(',',':'))
    light=12 if mats&{'lamp','lava','potion'} else 0
    index.append(f"{n} {light} "+';'.join(','.join(map(str,b[:6])) for b in g))
open(res+'/data/livingrealms/pieces.txt','w').write('\n'.join(index)+'\n')
print('\nсвоих блоков:',len(index))
if '--preview' in sys.argv:
    for name,B in prev.items():
        boxes=[(x+b[0]/16,y+b[1]/16,z+b[2]/16,x+b[3]/16,y+b[4]/16,z+b[5]/16,b[6]) for (x,y,z),(s,g) in B.items() for b in(g or ((0,0,0,16,16,16,'door'),))]
        xs=[b[0] for b in boxes];zs=[b[2] for b in boxes]
        boxes.append((min(xs)-1,-.5,min(zs)-1,max(xs)+2,0,max(zs)+2,'grass'))
        render(boxes,750,625).save(f'/tmp/p_{name}.png')
    o=Image.new('RGB',(750*6,625*5),(198,222,240))
    for i,n in enumerate(NAMES):
        im=Image.open(f'/tmp/p_{n}.png');ImageDraw.Draw(im).text((8,6),n,fill=(0,0,0));o.paste(im,(i%6*750,i//6*625))
    o.save('/mnt/user-data/outputs/blocks_in_mod.png');o.resize((2400,o.height*2400//o.width)).save('/tmp/sheet.png')

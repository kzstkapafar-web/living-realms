import math,collections,re,sys
src=open('tools/designs.py').read().split("font=ImageFont")[0]
def patch(a,b):
    global src
    assert a in src,a
    src=src.replace(a,b)
patch("def beast(x,z,y,body,head,w=1.6,h=.9):\n","def beast(x,z,y,body,head,w=1.6,h=.9):\n            return\n")  # животные: не блоки
patch("in((12.6,7),(13.5,6.4),(8.6,4))","in()")
patch("box(x,1,z+.2,'spruce',w,h,.2)","box(x,1,z+.2,'door',w,2,.2)")
patch("box(4,1,D-.8,'spruce',1,2,.2)","box(4,1,D-.8,'door',1,2,.2)")
patch("M={","M={'door':((90,60,30),'plank'),")
exec(src)
NAMES="house forge tavern bakery barn sawmill mine quarry pier stable hunter carpenter tanner weaver builders healer alchemist merchant townhall watchtower barracks castle well market chapel wall".split()
FULL=dict(cobble='cobblestone',mossy='mossy_cobblestone',andesite='andesite',sbrick='stone_bricks',cracked='cracked_stone_bricks',log='dark_oak_log',spruce='spruce_planks',oak='oak_planks',dark='dark_oak_planks',
slate='deepslate_tiles',slate2='deepslate_bricks',calcite='calcite',terra='white_terracotta',brick='bricks',clay='bricks',clay2='granite',thatch='bamboo_planks',thatch2='bamboo_planks',hay='hay_block',bread='hay_block',
vroof='purpur_block',vroof2='purpur_block',red='red_wool',yellow='yellow_wool',blue='blue_wool',green='green_wool',purple='purple_wool',wool='white_wool',pink='pink_wool',fish='light_blue_wool',sack='brown_wool',
hide='brown_terracotta',dye='brown_terracotta',grass='grass_block',dirt='coarse_dirt',gravel='coarse_dirt',stone='stone',stone2='tuff',coal='coal_block',ore='raw_iron_block',gold='raw_gold_block',ring='stripped_oak_wood',
iron='iron_block',potion='sea_lantern',leaves='oak_leaves[persistent=true]',azalea='azalea_leaves[persistent=true]')
FAM=dict(cobble='cobblestone',mossy='mossy_cobblestone',andesite='andesite',sbrick='stone_brick',cracked='stone_brick',spruce='spruce',oak='oak',dark='dark_oak',log='dark_oak',slate='deepslate_tile',slate2='deepslate_brick',
brick='brick',clay='brick',clay2='granite',thatch='bamboo',thatch2='bamboo',vroof='purpur',vroof2='purpur')
WOOD={'spruce':'spruce','oak':'oak','dark':'dark_oak','log':'dark_oak'}
def convert(boxes):
    cells=collections.defaultdict(list)
    for x0,y0,z0,x1,y1,z1,m in boxes:
        if (y1<=.2 and m!='water'):continue  # землю не заменяем
        for x in range(math.floor(x0+1e-6),math.ceil(x1-1e-6)):
            for y in range(math.floor(y0+1e-6),math.ceil(y1-1e-6)):
                for z in range(math.floor(z0+1e-6),math.ceil(z1-1e-6)):
                    o=(min(x1,x+1)-max(x0,x),min(y1,y+1)-max(y0,y),min(z1,z+1)-max(z0,z))
                    cells[x,y,z].append((o[0]*o[1]*o[2],o,(max(x0,x)-x,max(y0,y)-y,max(z0,z)-z),m))
    out={}
    for p,l in cells.items():
        door=[c for c in l if c[3]=='door' and p[1] in(1,2)]
        if door:out[p]=('door','spruce_door[facing=north,half=%s]'%('lower' if p[1]==1 else 'upper'));continue
        cloth=[c for c in l if c[3] in('red','blue','green','yellow','purple','wool') and c[1][1]<.3 and c[0]>=.07]
        if cloth and p[1]>=2:out[p]=(cloth[0][3],FULL[cloth[0][3]]);continue
        for v,o,at,m in sorted(l,key=lambda c:-c[0]*(1.6 if c[3] in('lamp','glass') else 1)):
            ox,oy,oz=o;b=None
            step=[c for c in l if c[3]==m and abs(c[1][0]-.5)<.01 and abs(c[1][1]-.5)<.01 and c[2][1]>.4 and c[1][2]>.9]
            if step and m in FAM:b=f"{FAM[m]}_stairs[facing={'east' if step[0][2][0]>.4 else 'west'}]"
            elif m=='water':p=(p[0],-1,p[2]) if p[1]==0 else p;b='water'
            elif m=='lamp':b='lantern'
            elif m=='lava':b='campfire'
            elif m=='glass':b='glass_pane'
            elif m=='door' or v<.04:continue
            elif m=='iron' and ox<.3 and oz<.3 and oy>.5:b='chain'
            elif m=='iron' and v<.3:
                if min(ox,oz)<.25 and oy>.5:b='iron_bars'
                else:continue
            elif m in('red','blue','green','purple','wool','yellow','calcite') and min(ox,oz)<.2:
                if v<.06:continue
                b=FULL[m]
            elif m in WOOD and ox<.45 and oz<.45 and oy>=.55:b=WOOD[m]+'_fence'
            elif m in WOOD and min(ox,oz)<=.22 and oy>.5 and v>=.08:
                side=('south' if at[2]<.5 else 'north') if oz<ox else ('east' if at[0]<.5 else 'west')
                b=f'{WOOD[m]}_trapdoor[facing={side},open=true]'
            elif oy<.66 and ox>=.7 and oz>=.7 and v>=.15 and m in FAM:b=f"{FAM[m]}_slab[type={'top' if at[1]>.3 else 'bottom'}]"
            elif v>=.3:b='dark_oak_log' if m=='log' else FULL.get(m)
            elif m in('leaves','azalea') and v>=.12:b=FULL[m]
            if b:out[p]=(m,b);break
    near=[(a,b,c) for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1) if 0<abs(a)+abs(b)+abs(c)<=2]
    seen={p for p in out if p[1]<=0};q=list(seen)
    while q:
        x,y,z=q.pop()
        for a,b,c in near:
            n=(x+a,y+b,z+c)
            if n in out and n not in seen:seen.add(n);q.append(n)
    dropped=len(out)-len(seen);out={p:out[p] for p in seen}
    def joins(n,kind):
        s=out.get(n,('', ''))[1]
        return s.endswith(kind) or (s and '[' not in s and not any(k in s for k in('fence','pane','bars','chain','lantern','campfire','water')))
    final={}
    for (x,y,z),(m,s) in out.items():
        if s.endswith('_fence') or s in('glass_pane','iron_bars'):
            k='_fence' if s.endswith('_fence') else s
            sides={d:str(bool(joins(n,k))).lower() for d,n in(('north',(x,y,z-1)),('south',(x,y,z+1)),('west',(x-1,y,z)),('east',(x+1,y,z)))}
            s+='['+','.join(f'{d}={w}' for d,w in sides.items())+']'
        if s=='lantern':
            above=(x,y+1,z) in out
            if not above and (x,y-1,z) not in out:continue
            s+='[hanging=%s]'%str(above).lower()
        final[x,y,z]=(m,'minecraft:'+s)
    return final,dropped
for k,name in enumerate(NAMES):
    B,dropped=convert(scene(k))
    late=('lantern','trapdoor','chain','campfire','water')
    order=sorted(B,key=lambda p:(any(w in B[p][1] for w in late),p[1],p[2],p[0]))
    open(f'src/main/resources/data/livingrealms/blueprints/{name}.txt','w').write(''.join(f'{x} {y} {z} {B[x,y,z][1]}\n' for x,y,z in order))
    print(name,len(B),dropped,end='; ')
    if '--preview' in sys.argv:
        boxes=[]
        for (x,y,z),(m,s) in B.items():
            h=.5 if '_slab' in s else 1
            if '_stairs' in s:boxes+=[(x,y,z,x+1,y+.5,z+1,m),(x+(.5 if 'east' in s else 0),y+.5,z,x+(1 if 'east' in s else .5),y+1,z+1,m)]
            elif 'fence' in s or 'chain' in s or 'lantern' in s:boxes.append((x+.35,y,z+.35,x+.65,y+(1 if 'lantern' not in s else .5),z+.65,m))
            elif 'pane' in s or 'bars' in s:boxes.append((x,y,z+.45,x+1,y+1,z+.55,m))
            else:boxes.append((x,y+(.5 if 'type=top' in s else 0),z,x+1,y+(.5 if 'type=top' in s else 0)+h,z+1,m))
        xs=[b[0] for b in boxes];zs=[b[2] for b in boxes]
        boxes+=[(x,-1,z,x+1,0,z+1,'grass') for x in range(int(min(xs))-1,int(max(xs))+2) for z in range(int(min(zs))-1,int(max(zs))+2) if (x,-1,z) not in B]
        render(boxes,520,440).save(f'/tmp/p_{name}.png')
if '--preview' in sys.argv:
    o=Image.new('RGB',(520*6,440*5),(198,222,240))
    for k,n in enumerate(NAMES):
        im=Image.open(f'/tmp/p_{n}.png');ImageDraw.Draw(im).text((8,6),n,fill=(0,0,0));o.paste(im,(k%6*520,k//6*440))
    o.resize((2400,o.height*2400//o.width)).save('/tmp/sheet.png')

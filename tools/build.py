"""Все постройки из ванильных блоков. Запуск: python3 tools/build.py  (дом описан в house.py)"""
import os,glob
OUT='src/main/resources/data/livingrealms/blueprints'
for f in glob.glob(OUT+'/*.txt'):os.remove(f)
ALL={}
exec(open('tools/house.py').read());ALL['house']=H
def put(x,y,z,s):B[x,y,z]=s if ':' in s else 'minecraft:'+s
def cut(x,y,z):B.pop((x,y,z),None)
def box(x0,y0,z0,x1,y1,z1,s):
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            for z in range(z0,z1+1):put(x,y,z,s)
def door(x,z,f='north',y=1):
    put(x,y,z,f'spruce_door[facing={f},half=lower]');put(x,y+1,z,f'spruce_door[facing={f},half=upper]')
def chair(x,z,f,y=1):put(x,y,z,f'livingrealms:chair[facing={f}]')
def table(x,z,y=1):put(x,y,z,'oak_fence');put(x,y+1,z,'oak_pressure_plate')
def bed(x,z,y=1,c='red'):put(x,y,z+1,f'{c}_bed[facing=north,part=foot]');put(x,y,z,f'{c}_bed[facing=north,part=head]')
def row(x,z,items,y=1,dx=1,dz=0):
    for i,s in enumerate(items):
        if s:put(x+i*dx,y,z+i*dz,s)
def lamp(x,z,top,y=3):  # фонарь на цепи под потолком
    for k in range(y+1,top):put(x,k,z,'chain[axis=y]')
    put(x,y,z,'lantern[hanging=true]')
def chimney(x,z,top,y=1):box(x,y,z,x,top,z,'bricks');put(x,top+1,z,'campfire[lit=true]')
def gable(W,D,h,roof,wall,x0=0,z0=0,over=True):
    n=(W+1)//2
    for i in range(n):
        for z in range(z0-over,z0+D+over):
            m='dark_oak' if over and z in(z0-1,z0+D) else roof
            put(x0-1+i,h+1+i,z,f'{m}_stairs[facing=east]');put(x0+W-i,h+1+i,z,f'{m}_stairs[facing=west]')
        for x in range(x0+i,x0+W-i):
            if i:
                for z in(z0,z0+D-1):put(x,h+1+i,z,'dark_oak_log[axis=y]' if x==x0+W//2 else wall)
    for z in range(z0-over,z0+D+over):put(x0+W//2,h+1+n,z,'dark_oak_planks')
    return h+1+n
def hiproof(x0,z0,x1,z1,y,roof):
    i=0
    while True:
        a,b,c,d,Y=x0+i,z0+i,x1-i,z1-i,y+i
        if a>=c or b>=d:
            box(a,Y,b,max(a,c),Y,max(b,d),'dark_oak_planks');return Y
        for x in range(a+1,c):put(x,Y,b,f'{roof}_stairs[facing=south]');put(x,Y,d,f'{roof}_stairs[facing=north]')
        for z in range(b+1,d):put(a,Y,z,f'{roof}_stairs[facing=east]');put(c,Y,z,f'{roof}_stairs[facing=west]')
        for x,z,f,sh in((a,b,'south','outer_left'),(c,b,'south','outer_right'),(a,d,'north','outer_right'),(c,d,'north','outer_left')):
            put(x,Y,z,f'{roof}_stairs[facing={f},shape={sh}]')
        for x in range(a+1,c):
            for z in range(b+1,d):
                if x in(a+1,c-1) or z in(b+1,d-1):put(x,Y,z,'dark_oak_planks')
        i+=1
def hall(W,D,h=3,base='cobblestone',wall='calcite',roof='deepslate_tile',floor='spruce_planks',doors=None,loft=False,windows=True,hip=False):
    for x in range(W):
        for z in range(D):
            edge=x in(0,W-1) or z in(0,D-1)
            put(x,0,z,base if edge else floor)
            if not edge:
                if loft:put(x,h+1,z,'spruce_planks')
                continue
            corner=x in(0,W-1) and z in(0,D-1)
            post=corner or (z in(0,D-1) and x%3==0) or (x in(0,W-1) and z%3==0)
            for y in range(1,h+1):put(x,y,z,'dark_oak_log[axis=y]' if post else base if y==1 else wall)
            put(x,h+1,z,'dark_oak_log[axis=%s]'%('x' if z in(0,D-1) else 'z'))
    if windows:
        for x in range(1,W-1):
            if x%3==1 and abs(x-W//2)>1:
                for z in(0,D-1):put(x,2,z,'glass_pane')
        for z in range(1,D-1):
            if z%3:
                for x in(0,W-1):put(x,2,z,'glass_pane')
    for x in (doors if doors is not None else [W//2]):door(x,D-1)
    top=hiproof(-1,-1,W,D,h+1,roof) if hip else gable(W,D,h,roof,wall)
    if loft:  # лестница на чердак вдоль правой стороны
        sx=W-3
        for i in range(h+1):put(sx,1+i,D-3-i,'spruce_stairs[facing=north]')
        for z in range(D-5,D-2):cut(sx,h+1,z)
        for z in range(D-5,D-2):put(sx-1,h+2,z,'oak_fence')
        lamp(W//2,D//2,top,h+4)
        put(W//2,h,D//2,'lantern[hanging=true]')
    else:lamp(W//2,D//2,top)
    for x in(W//2-1,W//2,W//2+1):put(x,3,D,'dark_oak_slab[type=bottom]')
    put(W//2-1,2,D,'lantern[hanging=true]')
    return top
def pyramid(x0,z0,x1,z1,y,roof):
    i=0
    while x0+i<=x1-i:
        a,b,c,d=x0+i,z0+i,x1-i,z1-i;Y=y+i
        if a==c:put(a,Y,b,'dark_oak_planks');break
        for x in range(a+1,c):put(x,Y,b,f'{roof}_stairs[facing=south]');put(x,Y,d,f'{roof}_stairs[facing=north]')
        for z in range(b+1,d):put(a,Y,z,f'{roof}_stairs[facing=east]');put(c,Y,z,f'{roof}_stairs[facing=west]')
        for x,z,f,s in((a,b,'south','outer_left'),(c,b,'south','outer_right'),(a,d,'north','outer_right'),(c,d,'north','outer_left')):
            put(x,Y,z,f'{roof}_stairs[facing={f},shape={s}]')
        for x in range(a+1,c):
            for z in range(b+1,d):
                if x in(a+1,c-1) or z in(b+1,d-1):put(x,Y,z,'dark_oak_planks')
        i+=1
def tower(x0,z0,s,floors,roof='deepslate_tile',mat='stone_bricks',dz=True):
    """Квадратная башня: этажи по 4 блока, приставная лестница по северной стене."""
    x1,z1=x0+s-1,z0+s-1;H_=floors*4
    box(x0,0,z0,x1,0,z1,'cobblestone')
    for x in range(x0+1,x1):
        for z in range(z0+1,z1):
            for y in range(1,H_+1):cut(x,y,z)
    for y in range(1,H_+1):
        for x in range(x0,x1+1):
            for z in range(z0,z1+1):
                if x in(x0,x1) or z in(z0,z1):put(x,y,z,'mossy_cobblestone' if y==1 else mat)
                elif y%4==0:put(x,y,z,'spruce_planks')
    cx,cz=x0+s//2,z0+s//2
    for f in range(floors):
        for x,z in((x0,cz),(x1,cz),(cx,z1)):
            if f:put(x,f*4+2,z,'glass_pane')
        put(x1-1,f*4+1,z0+1,'barrel[facing=up]')
        if f<floors-1:put(x1-1,f*4+3,cz,'lantern[hanging=true]')
    for y in range(1,H_+1):put(x0+1,y,z0+1,'ladder[facing=south]')
    if dz:door(cx,z1)
    for x in range(x0,x1+1,2):put(x,H_+1,z0,mat);put(x,H_+1,z1,mat)
    for z in range(z0,z1+1,2):put(x0,H_+1,z,mat);put(x1,H_+1,z,mat)
    for x in(x0,x1):
        for z in(z0,z1):box(x,H_+1,z,x,H_+3,z,'dark_oak_fence')
    pyramid(x0-1,z0-1,x1+1,z1+1,H_+4,roof)
def pen(x0,z0,x1,z1,gate):
    for x in range(x0,x1+1):put(x,0,z0,'oak_fence');put(x,0,z1,'oak_fence')
    for z in range(z0,z1+1):put(x0,0,z,'oak_fence');put(x1,0,z,'oak_fence')
    put(*gate,'oak_fence_gate[facing=south]')
def stall(x,z,c):
    for a in(0,3):box(x+a,0,z,x+a,2,z,'oak_fence')
    for i in range(4):
        for k in(0,1,2):put(x+i,3,z+k,f'{c if i%2 else "white"}_wool')
    row(x+1,z+2,['barrel[facing=up]','barrel[facing=south]'],y=0)
def wallrun(x0,x1,z,h=5,gate=()):
    for x in range(x0,x1+1):
        for k in(0,1):
            for y in range(h):
                if not(x in gate and y<4):put(x,y,z+k,'mossy_cobblestone' if y==0 else 'stone_bricks')
        if x%2==0:put(x,h,z+1,'stone_bricks')
    for x in(min(gate)-1,max(gate)+1) if gate else():
        for y in(3,):put(x,y,z+2,'red_wall_banner[facing=south]')

def lean_to(x0,z0,d,items,floor='cobblestone',roof='dark_oak'):
    """Пристройка-навес справа: пол, столбы, крыша в два уровня и рабочие блоки."""
    for x in range(x0,x0+4):
        for z in range(z0,z0+d):
            put(x,0,z,floor);put(x,3,z,f'{roof}_slab[type={"top" if x<x0+2 else "bottom"}]')
    for z in(z0,z0+d-1):box(x0+3,1,z,x0+3,2,z,'oak_fence')
    for i,it in enumerate(items):
        if it:put(x0+1,1,z0+1+i,it)
def oven(x0,z0):
    box(x0,0,z0,x0+3,0,z0+3,'stone_bricks');box(x0,1,z0,x0+3,1,z0+3,'bricks')
    box(x0+1,2,z0+1,x0+2,2,z0+2,'bricks');put(x0+1,1,z0+3,'campfire[lit=true]');box(x0+2,3,z0+1,x0+2,5,z0+1,'bricks')
def flag(x,y,z,c):box(x,y,z,x,y+2,z,'dark_oak_fence');put(x,y+2,z+1,f'{c}_wool');put(x,y+1,z+1,f'{c}_wool')
def b_forge():
    hall(9,9,roof='deepslate_tile',base='stone_bricks',floor='cobblestone',doors=[4])
    for x in(1,2,3,5,6,7):
        for y in(1,2,3):cut(x,y,8)
    for y in(1,2,3):cut(8,y,4)
    row(1,1,['blast_furnace[facing=south]','furnace[facing=south]','smithing_table','crafting_table'])
    row(1,4,['lava_cauldron','anvil[facing=north]'],dx=2);row(7,6,['grindstone[face=floor,facing=west]','water_cauldron[level=3]'],dz=1,dx=0)
    row(5,1,['chest[facing=south]','chest[facing=south]']);chimney(1,2,11,y=2);put(1,1,2,'bricks')
    lean_to(9,1,7,['anvil[facing=east]','water_cauldron[level=3]','grindstone[face=floor,facing=east]',None,'coal_block'],roof='deepslate_brick')
def b_tavern():
    top=hall(11,11,base='stone_bricks',roof='brick',loft=True,doors=[5])
    row(1,1,['barrel[facing=south]']*4);row(1,2,['barrel[facing=south]'],y=1);row(1,3,['oak_planks']*4);put(2,2,3,'brewing_stand');put(3,2,3,'cake');cut(4,1,3)
    for x,z in((2,6),(5,6),(5,3)):table(x,z);chair(x-1,z,'east');chair(x+1,z,'west')
    for x in(2,4,6):bed(x,1,y=5);put(x+1,5,1,'barrel[facing=up]')
    row(1,7,['chest[facing=east]'],y=5);chimney(9,1,12)
    lean_to(11,3,7,['barrel[facing=up]','oak_fence',None,'oak_fence','barrel[facing=east]'],floor='spruce_planks',roof='spruce')
    for z in(5,7):put(12,2,z,'oak_pressure_plate');chair(13,z,'west')
def b_bakery():
    hall(9,9,roof='brick',doors=[4],hip=True)
    row(1,1,['furnace[facing=south]','furnace[facing=south]','smoker[facing=south]','barrel[facing=up]','composter','hay_block','hay_block'])
    for x in(1,2,3):put(x,1,5,'spruce_slab[type=top]')
    put(2,2,5,'cake');row(7,4,['barrel[facing=up]','crafting_table'],dx=0,dz=1);oven(10,2)
def b_barn():
    hall(11,9,h=4,wall='oak_planks',roof='brick',doors=[4,5,6],windows=False)
    for x,z,h in((1,1,3),(2,1,2),(1,2,2),(9,1,3),(8,1,2),(9,2,2),(9,3,1)):box(x,1,z,x,h,z,'hay_block')
    row(1,5,['composter','chest[facing=east]','barrel[facing=up]'],dx=0,dz=1);row(4,1,['barrel[facing=south]']*3)
    for x in range(13,20):
        for z in range(0,9):
            if x in(13,19) or z in(0,8):put(x,0,z,'cobblestone')
            elif x==16:put(x,0,z,'water')
            else:put(x,0,z,'farmland[moisture=7]');put(x,1,z,'wheat[age=7]')
def b_sawmill():
    box(0,0,0,8,0,6,'spruce_planks')
    for x in(0,4,8):
        for z in(0,6):box(x,1,z,x,3,z,'dark_oak_log[axis=y]')
    for x in range(1,8):
        if x!=4:put(x,1,0,'cobblestone');put(x,2,0,'spruce_planks');put(x,3,0,'spruce_planks')
    for x in range(9):put(x,4,0,'dark_oak_log[axis=x]');put(x,4,6,'dark_oak_log[axis=x]')
    for z in range(1,6):put(0,4,z,'dark_oak_log[axis=z]');put(8,4,z,'dark_oak_log[axis=z]')
    top=gable(9,7,3,'spruce','oak_planks');lamp(4,3,top)
    row(2,3,['stripped_oak_log[axis=x]','stonecutter[facing=south]','stripped_oak_log[axis=x]']);row(5,1,['crafting_table','chest[facing=south]','barrel[facing=up]'])
    for i in range(3):box(1,i+1 if i<2 else 2,1,3 if i==0 else 2,i+1 if i<2 else 2,1,'spruce_log[axis=x]')
    for x in range(9,12):
        for z in range(-1,8):put(x,0,z,'water' if x==10 and -1<z<7 else 'cobblestone')
    box(8,1,3,8,3,3,'dark_oak_log[axis=y]');put(9,3,3,'dark_oak_log[axis=x]')
    for y in range(1,7):
        for z in range(0,7):
            r=((y-3)**2+(z-3)**2)**.5
            if 2.2<=r<=3.2:put(10,y,z,'spruce_planks')
            elif y==3 or z==3:put(10,y,z,'spruce_fence')
    for y,z,n in((0,8,5),(1,8,4),(0,9,4),(1,9,3),(2,8,2)):box(0,y,z,n,y,z,'spruce_log[axis=x]')
    for y in range(3):box(6,y,9,8-y,y,10,'oak_planks')
def b_mine():
    pick=lambda x,y,z:['stone','stone','andesite','stone','cobblestone','stone','tuff','stone','iron_ore','stone','coal_ore'][(x*7+y*13+z*5)%11]
    for x in range(-2,11):
        for z in range(0,7):
            for y in range(0,max(1,8-abs(x-4)-max(0,2-z))):
                if not(3<=x<=5 and y<3 and z>=2):put(x,y,z,pick(x,y,z))
    put(2,1,5,'gold_ore');put(6,1,3,'iron_ore')
    for z in(6,4,2):
        for y in range(3):
            if z==6:put(3,y,z,'dark_oak_fence');put(5,y,z,'dark_oak_fence')
        for x in(3,4,5):put(x,3,z,'dark_oak_log[axis=x]')
    put(4,2,4,'lantern[hanging=true]');put(4,2,2,'lantern[hanging=true]')
    for z in range(2,13):put(4,0,z,'rail[shape=north_south]')
    for x in(8,11):
        for z in(8,11):box(x,0,z,x,6,z,'spruce_log[axis=y]')
    box(8,7,8,11,7,11,'spruce_planks')
    for x in range(8,12):put(x,8,8,'spruce_fence');put(x,8,11,'spruce_fence')
    for z in(9,10):put(8,8,z,'spruce_fence');put(11,8,z,'spruce_fence')
    box(9,3,9,9,6,9,'chain[axis=y]');put(9,2,9,'cauldron');hiproof(7,7,12,12,10,'deepslate_tile')
    for x,z in((8,8),(11,8),(8,11),(11,11)):box(x,8,z,x,9,z,'spruce_fence')
    for x in(-2,1):
        for z in(8,11):box(x,0,z,x,2,z,'spruce_fence')
    box(-2,3,8,1,3,11,'spruce_slab[type=bottom]')
    row(-1,9,['blast_furnace[facing=south]','barrel[facing=up]'],y=0);row(-1,10,['chest[facing=south]','crafting_table'],y=0)
    row(1,13,['coal_block','raw_iron_block','raw_gold_block'],y=0,dx=3);put(1,1,13,'coal_block');put(4,0,13,'raw_iron_block')
def b_quarry():
    pick=lambda x,y,z:['stone','stone','andesite','stone','stone','tuff','stone','diorite','stone'][(x*5+y*7+z*3)%9]
    for x in range(0,15):
        for z in range(0,9):
            h=max(0,7-z) if 3<x<11 else max(0,8-z//2-(0 if x in(0,14) else 1))
            for y in range(h):put(x,y,z,pick(x,y,z))
    for x in range(4,11):
        for z in range(1,7):put(x,7-z,z,'stone_stairs[facing=north]' if x==7 else pick(x,7-z,z))
    for x,z in((0,9),(1,9),(0,10),(2,11),(12,9),(13,9),(12,10)):put(x,0,z,'stone_bricks')
    put(0,1,9,'stone_bricks');put(12,1,9,'polished_andesite');put(13,0,11,'polished_diorite')
    box(9,0,11,9,6,11,'dark_oak_log[axis=y]')
    for x in range(5,9):put(x,6,11,'dark_oak_log[axis=x]')
    put(9,4,10,'dark_oak_fence');box(5,3,11,5,5,11,'chain[axis=y]');put(5,2,11,'polished_andesite')
    for x in(-5,-1):
        for z in(5,10):box(x,0,z,x,3,z,'spruce_log[axis=y]')
    for x in range(-5,0):put(x,4,5,'spruce_log[axis=x]');put(x,4,10,'spruce_log[axis=x]')
    gable(5,6,3,'spruce','spruce_planks',x0=-5,z0=5)
    row(-4,6,['stonecutter[facing=south]','chest[facing=south]','barrel[facing=up]'],y=0);row(-4,8,['grindstone[face=floor,facing=south]','crafting_table'],y=0)
def b_market():
    for x in range(-1,18):
        for z in range(-1,14):put(x,0,z,['cobblestone','cobblestone','gravel','andesite','stone_bricks'][(x*3+z*7)%5])
    for x,z,c,goods in((0,0,'red',['melon','pumpkin']),(6,0,'blue',['barrel[facing=up]','cake']),(12,0,'green',['hay_block','composter']),(0,8,'yellow',['pumpkin','melon']),(12,8,'purple',['bookshelf','barrel[facing=south]'])):
        for a in(0,4):
            for b in(0,3):box(x+a,1,z+b,x+a,3,z+b,'spruce_fence')
        for i in range(5):
            box(x+i,4,z,x+i,4,z+3,f'{c if i%2 else "white"}_wool')
        row(x+1,z+2,['spruce_slab[type=top]',goods[0],'spruce_slab[type=top]']);put(x+1,2,z+2,'potted_poppy');row(x+1,z,[goods[1],'chest[facing=south]','barrel[facing=up]'])
    for x in range(7,10):
        for z in range(5,8):put(x,1,z,'water' if(x,z)==(8,6) else 'stone_bricks')
    for x,z in((7,5),(9,5),(7,7),(9,7)):box(x,2,z,x,3,z,'stone_brick_wall');put(x,4,z,'lantern')
    for x in(7,8,9):put(x,1,11,'spruce_stairs[facing=south]')
    for x,z in((-1,6),(17,6),(5,13),(11,13)):box(x,1,z,x,2,z,'dark_oak_fence');put(x,3,z,'lantern')
def b_pier():
    hall(7,7,wall='spruce_planks',doors=[3],roof='deepslate_tile')
    row(1,1,['barrel[facing=up]','barrel[facing=up]','smoker[facing=south]','crafting_table','chest[facing=south]']);table(1,4);chair(2,4,'west')
    for x in range(-3,11):
        for z in range(9,16):put(x,0,z,'cobblestone' if x in(-3,10) or z in(9,15) else 'water')
    for z in range(8,14):
        for x in(2,3,4):put(x,1,z,'spruce_slab[type=bottom]')
    for z in(10,13):
        for x in(2,4):put(x,0,z,'spruce_log[axis=y]')
    for x in(2,3,4):put(x,0,7,'cobblestone');put(x,0,8,'cobblestone')
def b_stable():
    hall(9,7,wall='oak_planks',roof='bamboo',floor='coarse_dirt',doors=[3,4,5],windows=False)
    for x,z in((1,1),(2,1),(7,1),(7,2)):put(x,1,z,'hay_block')
    for z in(1,2,3):put(3,1,z,'oak_fence');put(5,1,z,'oak_fence')
    row(1,3,['water_cauldron[level=3]']);row(7,4,['composter','chest[facing=west]'],dx=0,dz=1)
    pen(11,0,20,9,(11,0,7));row(14,4,['hay_block','hay_block'],y=0);put(17,0,2,'water_cauldron[level=3]')
def b_hunter():
    hall(7,9,wall='spruce_log[axis=x]',roof='spruce',doors=[3])
    row(1,1,['fletching_table','chest[facing=south]','barrel[facing=up]','smoker[facing=south]','crafting_table']);bed(1,3,c='brown');table(5,5);chair(4,5,'east')
    for x in(9,12):box(x,0,2,x,2,2,'spruce_fence')
    for x in(10,11):put(x,2,2,'spruce_fence')
    put(10,0,7,'campfire[lit=true]');put(9,0,7,'spruce_log[axis=y]');put(11,0,7,'spruce_log[axis=y]');put(12,0,5,'target')
def b_carpenter():
    hall(9,9,h=4,wall='oak_planks',roof='spruce',doors=[4],hip=True)
    row(1,1,['crafting_table','crafting_table','stonecutter[facing=south]','fletching_table','barrel[facing=up]','chest[facing=south]','chest[facing=south]'])
    for z in(4,5):put(1,1,z,'stripped_oak_log[axis=z]');put(7,1,z,'oak_planks')
    table(3,5);chair(4,5,'west')
    lean_to(9,2,6,['crafting_table','stripped_oak_log[axis=z]','stripped_oak_log[axis=z]','stonecutter[facing=west]'],floor='spruce_planks',roof='spruce')
def b_tanner():
    hall(9,7,wall='brown_terracotta',roof='deepslate_brick',doors=[4])
    row(1,1,['cauldron','water_cauldron[level=3]','water_cauldron[level=3]']);row(5,1,['barrel[facing=up]','chest[facing=south]','crafting_table'])
    for x in(10,12,14):
        box(x,0,2,x,1,2,'oak_fence');put(x,2,2,'brown_wool')
    for x in(10,12):put(x,0,5,'water_cauldron[level=3]')
    lean_to(-4,1,5,['cauldron','water_cauldron[level=3]','barrel[facing=up]'],roof='oak') if False else None
    flag(11,0,7,'brown')
def b_weaver():
    hall(9,9,wall='white_terracotta',roof='brick',doors=[4],hip=True)
    row(1,1,['loom[facing=south]','loom[facing=south]','crafting_table','barrel[facing=up]','red_wool','blue_wool','yellow_wool'])
    for x in(3,4,5):
        for z in(3,4,5):put(x,1,z,'red_carpet' if (x+z)%2 else 'white_carpet')
    row(1,5,['chest[facing=east]','chest[facing=east]'],dx=0,dz=1)
    for i,c in enumerate(('red','blue','yellow','purple')):
        x=10+i;put(x,0,3,'oak_fence');put(x,1,3,'oak_fence');put(x,2,3,f'{c}_wool')
def b_builders():
    hall(9,11,base='stone_bricks',wall='oak_planks',loft=True,doors=[4])
    row(1,1,['cartography_table','crafting_table','stonecutter[facing=south]','chest[facing=south]','chest[facing=south]','barrel[facing=up]','barrel[facing=up]'])
    table(2,5);chair(1,5,'east');chair(3,5,'west');bed(2,1,y=5,c='yellow');row(3,1,['barrel[facing=up]'],y=5)
    lean_to(9,3,7,['stone_bricks','bricks','oak_planks','stonecutter[facing=west]','chest[facing=west]'])
    for x in(-1,):
        box(x,0,2,x,6,2,'spruce_fence');box(x,0,8,x,6,8,'spruce_fence')
        for y in(3,6):box(x,y,2,x,y,8,'spruce_planks')
def b_healer():
    hall(9,11,wall='calcite',roof='spruce',doors=[4],hip=True)
    for x in(1,3):bed(x,1,c='white')
    row(5,1,['brewing_stand','water_cauldron[level=3]','bookshelf']);row(1,5,['bookshelf','bookshelf','chest[facing=east]'],dx=0,dz=1);table(6,6);chair(5,6,'east')
    row(7,3,['potted_poppy'],y=2);put(7,1,3,'oak_planks')
    for x in(10,11,12,13):
        for z in range(1,10):put(x,0,z,'grass_block');put(x,1,z,['poppy','dandelion','cornflower','azure_bluet'][x-10])
    for x in range(9,15):
        for z in(0,10):box(x,0,z,x,2,z,'oak_fence' if x in(9,14) else 'glass')
        put(x,3,0,'oak_slab[type=bottom]');put(x,3,10,'oak_slab[type=bottom]')
    box(14,0,1,14,2,9,'glass');box(9,3,0,14,3,10,'glass')
def b_alchemist():
    tower(0,0,7,3,roof='purpur' if False else 'deepslate_tile',mat='stone_bricks')
    row(2,1,['brewing_stand','water_cauldron[level=3]','enchanting_table'],y=1)
    for z in(2,3,4):put(5,5,z,'bookshelf');put(5,6,z,'bookshelf')
    row(2,1,['lectern[facing=south]','cauldron'],y=5);row(2,1,['chest[facing=south]','brewing_stand'],y=9)
def b_merchant():
    hall(9,11,base='cobblestone',roof='brick',loft=True,doors=[4])
    for x in(1,2,3):put(x,1,6,'spruce_slab[type=top]')
    row(1,1,['barrel[facing=south]','barrel[facing=south]','chest[facing=south]','chest[facing=south]','barrel[facing=south]','crafting_table'])
    row(1,2,['barrel[facing=east]','barrel[facing=east]'],dx=0,dz=1);bed(2,1,y=5);row(3,1,['chest[facing=south]','chest[facing=south]'],y=5)
    stall(11,2,'blue')
def b_townhall():
    top=hall(13,11,h=3,base='stone_bricks',wall='calcite',loft=True,doors=[6])
    put(6,1,2,'lectern[facing=south]');row(1,1,['bookshelf']*4);row(8,1,['bookshelf']*4);row(1,1,['bookshelf']*4,y=2);row(8,1,['bookshelf']*4,y=2)
    for x in(3,4,5,6,7):put(x,1,5,'spruce_slab[type=top]')
    for x in(3,5,7):chair(x,4,'south');chair(x,6,'north')
    row(1,1,['chest[facing=south]','chest[facing=south]','cartography_table'],y=5);put(6,3,8,'bell[attachment=ceiling]')
    for x in(4,8):put(x,3,11,'red_wall_banner[facing=south]')
    tower(13,3,5,4,roof='brick');put(15,13,8,'bell[attachment=ceiling]');flag(15,22,5,'red') if False else None
def b_watchtower():
    tower(0,0,5,3,roof='brick');put(2,1,1,'grindstone[face=floor,facing=south]');put(2,9,1,'chest[facing=south]')
def b_barracks():
    hall(11,13,base='stone_bricks',wall='stone_bricks',loft=True,doors=[5])
    for x in(1,3,5,7):bed(x,1,c='blue')
    for x in(2,4,6):bed(x,1,y=5,c='blue')
    row(1,5,['chest[facing=east]']*3,dx=0,dz=1);row(5,6,['grindstone[face=floor,facing=south]','smithing_table']);table(3,8);chair(2,8,'east');chair(4,8,'west')
    tower(-6,4,5,3)
    for x in(13,15,17):box(x,0,4,x,0,4,'oak_fence');put(x,1,4,'hay_block');put(x,2,4,'carved_pumpkin[facing=south]')
def b_castle():
    wallrun(0,20,0,6);wallrun(0,20,19,6,gate=(9,10,11))
    for z in range(2,19):
        for x in(0,1,19,20):
            for y in range(6):put(x,y,z,'stone_bricks')
        if z%2==0:put(0,6,z,'stone_bricks');put(20,6,z,'stone_bricks')
    for x in(0,16):
        tower(x,0,5,3)                 # дверь во двор на юг
        tower(x,15,5,3,dz=False);door(x+2,15,'south')
    box(5,0,3,15,0,12,'stone_bricks')
    for y in range(1,9):
        for x in range(5,16):
            for z in range(3,13):
                if x in(5,15) or z in(3,12):put(x,y,z,'stone_bricks')
                elif y==4:put(x,y,z,'spruce_planks')
    for x in(7,9,11,13):
        for y in(2,6):put(x,y,3,'glass_pane');put(x,y,12,'glass_pane') if x!=9 else None
    door(10,12);put(9,2,12,'glass_pane')
    gable(11,10,8,'brick','stone_bricks',x0=5,z0=3,over=False)
    for x in range(6,15):put(x,9,3,'dark_oak_planks');put(x,9,12,'dark_oak_planks')
    for i in range(4):put(13,1+i,10-i,'stone_brick_stairs[facing=north]')
    for z in(8,9,10):cut(13,4,z)
    chair(10,4,'south');put(9,1,4,'lantern');put(11,1,4,'lantern')
    for z in range(5,11):put(10,1,z,'red_carpet')
    for x in(8,9,11,12):put(x,1,7,'spruce_slab[type=top]');chair(x,6,'south')
    bed(7,4,y=5);bed(9,4,y=5);row(11,4,['chest[facing=south]','chest[facing=south]','bookshelf'],y=5)
    lamp(10,8,15,6);put(8,3,8,'lantern[hanging=true]')
def b_well():
    for x in range(4):
        for z in range(4):
            put(x,0,z,'cobblestone');put(x,1,z,'stone_bricks' if x in(0,3) or z in(0,3) else 'water');put(x,4,z,'spruce_planks')
    for x in(0,3):
        for z in(0,3):box(x,2,z,x,3,z,'oak_fence')
    for x in(1,2):
        for z in(1,2):put(x,5,z,'spruce_slab[type=bottom]')
def b_chapel():
    hall(9,13,h=4,base='stone_bricks',wall='calcite',doors=[4])
    for z in(5,7,9):
        for x in(1,2,3,5,6,7):put(x,1,z,'spruce_stairs[facing=south]')
    put(4,1,2,'lectern[facing=south]');row(3,1,['candle[candles=3,lit=true]',None,'candle[candles=3,lit=true]'],y=2);put(3,1,1,'stone_bricks');put(5,1,1,'stone_bricks')
    tower(-6,6,5,3,roof='deepslate_tile');put(-4,11,8,'bell[attachment=ceiling]')
def b_wall():
    wallrun(0,16,1,6,gate=(7,8,9));tower(-5,0,5,2,roof='brick');tower(17,0,5,2,roof='brick')

def connect():
    def solid(n):
        s=B.get(n,'')
        return s and not any(k in s for k in('fence','pane','chain','lantern','water','ladder','carpet','slab','stairs','bed','door','wheat','plate','chair','banner','bars','_wall','rail','candle'))
    for (x,y,z),s in list(B.items()):
        kind='fence' if s.endswith('_fence') else 'pane' if s.endswith('pane') else 'wall' if s.endswith('_wall') else None
        if not kind:continue
        near=dict(north=(x,y,z-1),south=(x,y,z+1),west=(x-1,y,z),east=(x+1,y,z))
        yes={d:B.get(n,'').split('[')[0].endswith('_'+kind) or solid(n) for d,n in near.items()}
        v={d:('low' if a else 'none') if kind=='wall' else str(bool(a)).lower() for d,a in yes.items()}
        B[x,y,z]=s+'['+','.join(f'{d}={w}' for d,w in v.items())+']'
def check(name,B):
    """Опора по граням и пешая достижимость мебели и станков."""
    seen={p for p in B if p[1]<=0};q=list(seen)
    while q:
        x,y,z=q.pop()
        for n in((x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)):
            if n in B and n not in seen:seen.add(n);q.append(n)
    loose=[(p,B[p]) for p in set(B)-seen if '_stairs' not in B[p]]
    air=lambda p:p not in B or any(k in B[p] for k in('_door','carpet','pressure','ladder','rail','trapdoor','wheat','poppy','dandelion','cornflower','bluet','fence_gate','banner'))
    ladder=lambda p:'ladder' in B.get(p,'')
    def stand(p):
        x,y,z=p
        return y>=0 and air(p) and (air((x,y+1,z)) or ladder(p)) and (y==0 or (x,y-1,z) in B or ladder(p))
    xs=[p[0] for p in B];zs=[p[2] for p in B];ys=[p[1] for p in B]
    lo,hi=(min(xs)-2,min(zs)-2),(max(xs)+2,max(zs)+2)
    start=(lo[0],0,hi[1]);reach={start};q=[start]
    while q:
        x,y,z=q.pop()
        nxt=[(x+a,y+d,z+b) for a,b in((1,0),(-1,0),(0,1),(0,-1)) for d in(-1,0,1)]
        if ladder((x,y,z)) or ladder((x,y+1,z)):nxt+=[(x,y+1,z)]
        if ladder((x,y-1,z)):nxt+=[(x,y-1,z)]
        for n in nxt:
            if n not in reach and lo[0]<=n[0]<=hi[0] and lo[1]<=n[2]<=hi[1] and n[1]<=max(ys)+1 and (stand(n) or (ladder(n) and n[1]>=0)):
                reach.add(n);q.append(n)
    use=('chest','barrel','_bed','chair','table','furnace','smoker','anvil','loom','lectern','brewing','stonecutter','grindstone','composter')
    bad=[(p,B[p].split(':')[1].split('[')[0]) for p in B if any(k in B[p] for k in use) and not any((p[0]+a,p[1]+d,p[2]+b) in reach for a in range(-2,3) for b in range(-2,3) for d in(-1,0,1) if abs(a)+abs(b)<=2)]
    if loose or bad:print(name,'без опоры:',loose[:6],'недоступно:',bad[:6])
    return len(loose),len(bad)
total=[0,0]
for name in "forge tavern bakery barn sawmill mine quarry pier stable hunter carpenter tanner weaver builders healer alchemist merchant townhall watchtower barracks castle well market chapel wall".split():
    B={};globals()['b_'+name]();connect();ALL[name]=B
for name,B in ALL.items():
    a,b=check(name,B);total[0]+=a;total[1]+=b
    late=('lantern','trapdoor','door','potted','carpet','pressure','campfire','_bed','ladder','banner','water','wheat','rail','poppy','dandelion','cornflower','bluet','candle','bell','cake','brewing')
    order=sorted(B,key=lambda p:(any(k in B[p] for k in late),p[1],p[2],p[0]))
    open(f'{OUT}/{name}.txt','w').write(''.join(f'{x} {y} {z} {B[x,y,z]}\n' for x,y,z in order))
print('построек',len(ALL),'без опоры',total[0],'недоступно',total[1])

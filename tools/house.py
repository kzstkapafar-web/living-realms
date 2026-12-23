"""Жилой дом из ванильных блоков (+ стул мода). Ширина 9, глубина 9, два этажа."""
H={}
def put(x,y,z,s):H[x,y,z]=s if ':' in s else 'minecraft:'+s
def cut(x,y,z):H.pop((x,y,z),None)
def panes(x,y,z,a,b):put(x,y,z,f'glass_pane[{a}=true,{b}=true]')
for x in range(9):
    for z in range(9):
        edge=x in(0,8) or z in(0,8)
        put(x,0,z,'cobblestone' if edge else 'spruce_planks')
        put(x,4,z,('dark_oak_log[axis=x]' if z in(0,8) else 'dark_oak_log[axis=z]') if edge else 'spruce_planks')
        if edge:
            for y in(1,2,3):
                post=(x in(0,8) and z in(0,4,8)) or (z in(0,8) and x in(2,6))
                put(x,y,z,'dark_oak_log[axis=y]' if post else 'cobblestone' if y==1 else 'calcite')
for x in(1,7):
    for z in(0,8):panes(x,2,z,'east','west')
for x in(0,8):
    for z in(2,6):panes(x,2,z,'north','south')
put(4,1,8,'spruce_door[facing=north,half=lower]');put(4,2,8,'spruce_door[facing=north,half=upper]')
for i in range(5):  # крыша и фронтоны
    for z in range(-1,10):
        m='dark_oak' if z in(-1,9) else 'deepslate_tile'
        put(-1+i,4+i,z,f'{m}_stairs[facing=east]');put(9-i,4+i,z,f'{m}_stairs[facing=west]')
    for x in range(i,9-i):
        for z in(0,8):
            if i:put(x,4+i,z,'dark_oak_log[axis=y]' if x==4 else 'calcite')
for z in range(-1,10):put(4,9,z,'dark_oak_planks')
for z in(0,8):panes(4,6,z,'east','west')
for i,z in enumerate((6,5,4,3)):put(6,1+i,z,'spruce_stairs[facing=north]')  # лестница на чердак
for z in(4,5,6):cut(6,4,z)
for z in(4,5,6):put(5,5,z,'oak_fence[north=%s,south=%s]'%('true' if z>4 else 'false','true' if z<6 else 'false'))
put(6,5,7,'oak_fence')
# кухня и столовая
put(1,1,1,'smoker[facing=south]');put(2,1,1,'crafting_table');put(3,1,1,'barrel[facing=up]');put(1,1,2,'water_cauldron[level=3]')
put(2,1,5,'oak_fence');put(2,2,5,'oak_pressure_plate')
put(1,1,5,'livingrealms:chair[facing=east]');put(3,1,5,'livingrealms:chair[facing=west]')
for y in(1,2):
    for z in(1,2):put(7,y,z,'bookshelf')
put(5,1,1,'chest[facing=south]');put(7,1,7,'barrel[facing=up]')
for x in(3,4):
    for z in(3,4):put(x,1,z,'red_carpet')
put(4,3,4,'lantern[hanging=true]')
# спальня на чердаке
for x in(2,4):
    put(x,5,2,'red_bed[facing=north,part=foot]');put(x,5,1,'red_bed[facing=north,part=head]')
put(3,5,1,'barrel[facing=up]');put(3,6,1,'potted_poppy');put(2,5,7,'chest[facing=north]');put(3,5,7,'bookshelf')
for x in(3,4):
    for z in(4,5):put(x,5,z,'white_carpet')
put(4,8,4,'lantern[hanging=true]')
# дымоход над коптильней
for y in range(2,8):put(1,y,1,'bricks')
put(1,8,1,'campfire[lit=true]')
# крыльцо
put(4,0,9,'cobblestone_stairs[facing=north]')
for x in(3,4,5):put(x,3,9,'dark_oak_slab[type=bottom]')
put(3,2,9,'lantern[hanging=true]')
for x in(1,7):put(x,0,9,'flowering_azalea_leaves[persistent=true]')
for x in(0,2,6,8):put(x,2,9,'spruce_trapdoor[facing=south,open=true]')
# проверка: всё соединено гранями с землёй
seen={p for p in H if p[1]==0};q=list(seen)
while q:
    x,y,z=q.pop()
    for n in((x+1,y,z),(x-1,y,z),(x,y+1,z),(x,y-1,z),(x,y,z+1),(x,y,z-1)):
        if n in H and n not in seen:seen.add(n);q.append(n)
# ступени крыши касаются друг друга ребром: это нормально
bad=[(p,H[p]) for p in set(H)-seen if '_stairs' not in H[p]]
late=('lantern','trapdoor','door','potted','carpet','pressure','campfire','_bed')
order=sorted(H,key=lambda p:(any(k in H[p] for k in late),p[1],p[2],p[0]))
open('src/main/resources/data/livingrealms/blueprints/house.txt','w').write(''.join(f'{x} {y} {z} {H[x,y,z]}\n' for x,y,z in order))
print('дом:',len(H),'блоков, без опоры:',bad)

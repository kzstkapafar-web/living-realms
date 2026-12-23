import numpy as np, random
from PIL import Image,ImageDraw,ImageFont
# материалы: цвет, фактура
M={'vroof':((92,58,128),'tile'),'vroof2':((112,74,150),'tile'),'potion':((110,240,160),'glow'),'purple':((140,80,170),'noise'),'green':((80,150,80),'noise'),'dye':((150,95,55),'noise'),'hide':((170,120,82),'noise'),'fish':((140,170,180),'noise'),'pink':((222,160,150),'noise'),'wool':((232,228,218),'noise'),'stone':((126,126,128),'stone'),'stone2':((100,102,106),'stone'),'ore':((150,120,96),'stone'),'gold':((236,190,62),'stone'),'ring':((180,142,92),'plank'),'clay':((150,72,54),'tile'),'clay2':((170,90,62),'tile'),'thatch':((172,138,66),'tile'),'thatch2':((192,160,80),'tile'),'hay':((214,176,52),'plank'),'wheat':((204,180,84),'leaf'),'bread':((190,128,60),'noise'),'sack':((184,162,120),'noise'),'cobble':((122,122,122),'stone'),'mossy':((104,120,84),'stone'),'andesite':((142,144,140),'noise'),'sbrick':((128,129,132),'brick'),'cracked':((108,108,112),'brick'),
'log':((78,54,32),'bark'),'spruce':((112,82,50),'plank'),'oak':((168,134,82),'plank'),'dark':((62,42,26),'plank'),'slate':((68,70,82),'tile'),'slate2':((84,82,92),'tile'),
'calcite':((226,221,206),'noise'),'terra':((206,186,160),'noise'),'brick':((150,82,66),'brick'),'glass':((150,200,220),'glass'),'leaves':((70,120,48),'leaf'),'azalea':((96,140,60),'leaf'),
'red':((200,56,62),'noise'),'yellow':((228,190,60),'noise'),'blue':((90,110,200),'noise'),'grass':((96,142,62),'noise'),'gravel':((140,128,116),'stone'),'dirt':((118,88,60),'noise'),
'iron':((66,68,76),'noise'),'lamp':((255,196,90),'glow'),'lava':((240,110,25),'glow'),'water':((60,116,200),'noise'),'coal':((34,34,38),'stone'),'smoke':((200,200,204),'noise')}
def scene(kind):
    B=[];r=random.Random(kind+5)
    def box(x,y,z,m,w=1,h=1,d=1):B.append((x,y,z,x+w,y+h,z+d,m))
    mix=lambda *a:r.choice(a)
    def stair(x,y,z,m,up):  # высокая половина в сторону up
        box(x,y,z,m,1,.5,1)
        if up=='+x':box(x+.5,y+.5,z,m,.5,.5,1)
        if up=='-x':box(x,y+.5,z,m,.5,.5,1)
    def stones(x0,x1,z0,z1,y0,y1,ms):
        for x in range(x0,x1):
            for z in range(z0,z1):
                for y in range(y0,y1):box(x,y,z,r.choice(ms))
    def window(x,y,z):  # окно на передней стене: рама, ставни, ящик с цветами
        box(x,y,z+.45,'glass',1,2,.1);box(x+.45,y,z+.55,'dark',.1,2,.06);box(x,y+.95,z+.55,'dark',1,.1,.06)
        for dx in(-.55,1.0):box(x+dx,y,z+1,'spruce',.55,2,.15)
        box(x-.2,y+2,z+.8,'dark',1.4,.3,.6);box(x-.1,y-.45,z+1,'spruce',1.2,.45,.5)
        for i in range(5):
            box(x-.05+i*.23,y,z+1.05,'leaves',.22,.22,.35);box(x+i*.23,y+.2,z+1.1,mix('red','yellow','red','blue'),.13,.13,.13)
    def side_window(x,y,z):
        box(x+.4,y,z,'glass',.1,2,1);box(x+.5,y+.95,z,'dark',.08,.1,1);box(x+.5,y,z+.45,'dark',.08,2,.1)
        for dz in(-.55,1.0):box(x+1,y,z+dz,'spruce',.15,2,.55)
        box(x+.8,y+2,z-.2,'dark',.55,.3,1.4);box(x+1,y-.3,z-.1,'spruce',.35,.3,1.2)
    def roof(x0,x1,z0,z1,y,rm=('slate','slate','slate2'),gm=('calcite','calcite','terra')):  # скат вдоль z, свес на блок
        n=(x1-x0+2)//2
        for i in range(n):
            for z in range(z0-1,z1+1):
                edge=z in(z0-1,z1)
                for x,up in((x0-1+i,'+x'),(x1-i,'-x')):
                    stair(x,y+i,z,'dark' if edge else mix(*rm),up)
        mid=(x0+x1)//2
        for z in range(z0-1,z1+1):
            box(mid,y+n-.0,z,'dark',1,.5,1)
        for z in(z0-1,z1):box(mid+.35,y+n+.5,z+.35,'dark',.3,.9,.3)
        for i in range(n):  # фронтоны
            for x in range(x0+i,x1-i):
                for z in(z0,z1-1):box(x,y+i,z,'log' if x==mid else mix(*gm))
    def lantern(x,y,z,top):
        box(x+.45,y+.55,z+.45,'iron',.1,top-y-.55,.1);box(x+.32,y,z+.32,'lamp',.36,.45,.36);box(x+.27,y+.45,z+.27,'iron',.46,.12,.46)
    def barrel(x,y,z):
        box(x+.08,y,z+.08,'spruce',.84,1,.84)
        for h in(.15,.75):box(x+.05,y+h,z+.05,'iron',.9,.1,.9)
    def chimney(x,z,top):
        for y in range(1,top):
            for dx in(0,1):box(x+dx*(1 if y<5 else .5),y,z,mix('brick','brick','cobble') if y>3 else mix('cobble','andesite','mossy'),1 if y<5 else .5,1,1)
        box(x-.1,top,z-.1,'sbrick',1.2,.3,1.2);
        box(x+.3,top+.3,z+.3,'coal',.4,.15,.4)
    # земля и дорожка
    for x in range(*((-7,24) if kind in(20,21,25) else (-6,17))):
        for z in range(*((-4,19) if kind in(20,21,25) else (-3,14))):
            path=(3<=x<=5 and z>=8)
            box(x,-1,z,mix('gravel','gravel','dirt','cobble') if path else 'grass')
            if not path and (z>9 or x<-1 or x>12) and r.random()<.12:
                box(x+.4,0,z+.4,'azalea',.2,.3,.2);box(x+.43,.3,z+.43,mix('red','yellow','blue','calcite'),.14,.14,.14)
    def bush(x,z):
        box(x,0,z,'leaves',1,.9,1);box(x+.2,.9,z+.2,'azalea',.6,.35,.6)
    def house(W,D,h,walls,y0=1,z1=None,gaps=()):
        z1=D if z1 is None else z1
        for y in [round(y0+k,2) for k in range(h)]:
            for x in range(W):
                for z in(0,z1-1):
                    if not(z==z1-1 and (x,y) in gaps):box(x,y,z,mix(*walls))
            for z in range(1,z1-1):box(0,y,z,mix(*walls));box(W-1,y,z,mix(*walls))
        for x in sorted({0,W//4,W-1-W//4,W-1}):box(x,y0,z1-.7,'log',1,h,1)
        for z in sorted({0,(z1-1)//2,z1-1}):box(W-.7,y0,z,'log',1,h,1)
        box(0,y0+h-.3,z1-.6,'log',W+.4,.55,1);box(W-.6,y0+h-.3,0,'log',1,.55,z1+.4)
    def plinth(W,D):
        stones(0,W,0,D,0,1,['cobble','cobble','mossy','andesite'])
        for x in range(W):box(x,0,D,mix('sbrick','cobble','mossy'),1,.5,1)
        for z in range(D):box(W,0,z,mix('sbrick','cobble','mossy'),.5,.5,1)
    def door(x,z,w=1,h=2):
        box(x,1,z+.2,'spruce',w,h,.2);box(x+w-.3,2,z+.4,'iron',.12,.12,.1);box(x-.2,1+h,z+.5,'dark',w+.4,.3,.6)
    if kind==2:
        W,D=11,7;plinth(W,D)
        house(W,D,3,['sbrick','sbrick','cracked','andesite'],gaps={(5,1),(5,2),(2,2),(2,3),(8,2),(8,3)})
        box(0,4,0,'spruce',W,.4,D+1)
        for x in range(0,W,2):box(x+.3,3.6,D,'dark',.4,.4,1)
        house(W,D,3,['calcite','calcite','terra'],y0=4,z1=D+1,gaps={(x,y) for x in(2,5,8) for y in(5,6)})
        roof(0,W,0,D+1,7,('clay','clay','clay2'))
        door(5,D-1);window(2,2,D-1);window(8,2,D-1)
        for x in(2,5,8):window(x,5,D)
        side_window(W-1,2,2);side_window(W-1,5,2);side_window(W-1,5,5)
        lantern(3.9,2.5,D+.1,4);lantern(6.7,2.5,D+.1,4)
        box(10.4,3.3,D,'dark',.15,.15,2);box(10.2,2.2,D+1.3,'oak',.5,1,.6);box(10.4,3.2,D+1.5,'iron',.08,.1,.08);box(10.69,2.45,D+1.45,'yellow',.06,.45,.3)
        for x in(0,8):
            box(x+.8,0,D+2.2,'spruce',.3,.7,.3);box(x,0.7,D+1.9,'oak',2,.15,.9);box(x+.4,.85,D+2.2,'lamp',.15,.2,.15);box(x+1.3,.85,D+2.3,'spruce',.25,.3,.25)
            box(x+.2,0,D+3.1,'spruce',1.6,.45,.4)
        barrel(W,0,4);barrel(W,0,5);barrel(W,1,4.5);chimney(W,1,13);bush(-1,D)
    elif kind==3:
        W,D=8,7;plinth(W,D)
        house(W,D,4,['calcite','calcite','terra'],gaps={(1,2),(1,3),(5,1),(5,2)})
        roof(0,W,0,D,5,('thatch','thatch','thatch2'))
        door(5,D-1);window(1,2,D-1);side_window(W-1,2,3)
        for i in range(10):box(i*.4,3.7,D+.1,'red' if i%2 else 'calcite',.4,.15,1.3)
        for x in(0,3.8):box(x,0,D+1.2,'spruce',.2,3.75,.2)
        box(.2,0,D+.7,'spruce',3.4,.9,.8);box(.1,.9,D+.6,'oak',3.6,.15,1)
        for i in range(5):box(.35+i*.68,1.05,D+.85,'bread',.45,.28,.5)
        stones(9,12,2,5,0,1,['sbrick','cobble']);stones(9,12,2,5,1,2,['brick'])
        box(9.25,2,2.25,'brick',2.5,.6,2.5);box(9.6,2.6,2.6,'brick',1.8,.45,1.8);box(9.6,1.15,5,'iron',1.8,.75,.08);box(9.8,1.2,5.08,'lava',1.4,.55,.06)
        stones(10,11,2,3,3,7,['brick','brick','cobble']);box(9.9,7,1.9,'sbrick',1.2,.3,1.2)
        for x,y,z in((8,0,6),(8.9,0,6.3),(8.4,.8,6.1),(6.8,0,D+.4)):box(x,y,z,'sack',.8,.8,.7);box(x+.25,y+.8,z+.2,'spruce',.3,.15,.3)
        for i in range(3):
            for j in range(3-i):box(12.3,i*.5,1.5+j*.6+i*.3,'log',1.2,.5,.55)
        barrel(-1.3,0,D-1);bush(-1.5,1);lantern(3.1,2.6,D+.3,3.7)
    elif kind==4:
        W,D=10,8;plinth(W,D)
        house(W,D,4,['oak','oak','spruce'],gaps={(x,y) for x in(3,4,5,6) for y in(1,2,3)})
        roof(0,W,0,D,5,('clay','clay2','clay2'))
        for x0 in(3,5):
            box(x0,1,D-.6,'spruce',2,3,.25)
            for k in range(8):
                box(x0+k*.23,1+k*.34,D-.35,'dark',.3,.36,.1);box(x0+1.75-k*.23,1+k*.34,D-.35,'dark',.3,.36,.1)
        box(2.8,4,D-.5,'dark',4.4,.35,.7)
        box(4,5.2,D-.9,'dark',2,1.8,.95);box(4.2,5.4,D+.05,'hay',1.6,.9,.25);box(3.8,5,D,'spruce',2.4,.25,.5)
        side_window(W-1,2,2);side_window(W-1,2,5);lantern(1.9,2.4,D-.2,4)
        def bale(x,y,z):
            box(x,y,z,'hay');box(x-.02,y+.45,z-.02,'dark',1.04,.1,1.04)
        for p in((-1.5,0,6),(-1.5,0,7),(-1.5,1,6.4),(-2.6,0,6.5)):bale(*p)
        for x in range(11,16):
            for z in range(1,10):
                box(x,0,z,'dirt',1,.08,1) if x!=13 else box(x,0,z,'water',1,.05,1)
                if x!=13:
                    for a,b in((.1,.15),(.55,.3),(.3,.65),(.7,.75)):box(x+a,.08,z+b,'wheat',.2,r.uniform(.5,.9),.2)
        for x in range(11,17):box(x-.1,0,10.2,'spruce',.2,1,.2);box(x,.6,10.25,'spruce',.9,.14,.1) if x<16 else None
        box(13.4,0,5.4,'spruce',.2,1.8,.2);box(12.8,1.3,5.45,'spruce',1.4,.15,.15);box(13.2,1.8,5.2,'sack',.6,.5,.6);box(13,2.3,5,'thatch',1,.15,1)
        box(1,.45,D+2,'oak',2.4,.2,1.3)
        for z in(D+1.85,D+3.3):box(1.6,0,z,'dark',.9,.9,.15);box(1.9,.3,z-.05,'iron',.3,.3,.25)
        box(1.2,.65,D+2.1,'hay',1.9,.6,1.1);box(3.4,.55,D+2.55,'spruce',1.2,.12,.12);box(4.5,0,D+2.55,'spruce',.12,.67,.12)
    elif kind in(5,6,7):
        def post(x,z,h):
            box(x-.15,0,z-.15,'sbrick',1.3,.8,1.3);box(x+.1,.8,z+.1,'log',.8,h-.8,.8)
        def logx(x,y,z,n):  # лежащее бревно с годовыми кольцами
            box(x,y,z,'log',n,.7,.7);box(x+n,y+.08,z+.08,'ring',.04,.54,.54);box(x+n+.04,y+.25,z+.25,'spruce',.02,.2,.2)
        def rocks(x0,x1,z0,z1,h):
            for x in range(x0,x1):
                for z in range(z0,z1):
                    for y in range(h(x,z)):box(x,y,z,mix('stone','stone','stone2','andesite','cobble','mossy' if y<2 else 'stone'))
                    if h(x,z)>2 and r.random()<.25:box(x+.2,h(x,z),z+.2,mix('leaves','azalea'),.6,.3,.6)
    if kind==5:
        for x,z in((0,0),(4,0),(8,0),(0,6),(4,6),(8,6)):post(x,z,5)
        stones(0,9,0,7,-0,1,['spruce','spruce','oak'])
        for z in(0,6):
            box(0,4.6,z,'log',9,.5,1)
            for x in(0,8):box(x+(1 if x==0 else -.5),4.1,z+.3,'dark',.5,.5,.4)
        for x in(0,8):box(x,4.6,0,'log',1,.5,7)
        roof(0,9,0,7,5,('clay','dark','clay2') if False else ('spruce','spruce','dark'),('spruce','oak'))
        box(2,1,2.5,'oak',5,.2,1.6)
        for x in(2.2,6.5):
            for z in(2.6,3.7):box(x,.9,z,'dark',.3,.25,.3);box(x,1,z,'dark',.3,.1,.3)
        for i,(w,h) in enumerate(((.5,.2),(.9,.2),(1.1,.3),(.9,.2),(.5,.2))):box(4.5-w/2,1.2+sum((.2,.2,.3,.2,.2)[:i]),3.25,'iron',w,h,.1)
        logx(1.6,1.2,2.6,2.3)
        for i in range(3):
            for j in range(4-i):logx(-.5,i*.7,8+j*.7+i*.35,4)
        for i in range(6):box(6,i*.25,8+(i%2)*.1,'oak' if i%2 else 'ring',2.8,.25,1.6)
        for x in range(9,13):
            for z in range(-2,10):box(x,0,z,'water' if 9.5<x<12 else 'cobble',1,.15 if 9.5<x<12 else .45,1)
        for k in range(48):
            t=k/48*6.2832;y=3.1+2.7*np.sin(t);z=3.2+2.7*np.cos(t)
            box(10,y,z,'spruce',1,.5,.5)
            if k%6==0:
                box(9.9,y-.05,z-.05,'dark',1.3,.6,.6)
                for q in np.linspace(.08,.92,9):box(10.35,3.1+(y-3.1)*q,3.2+(z-3.2)*q,'dark',.3,.45,.45)
        box(8.5,3.1,3.2,'iron',3,.4,.4);box(11.4,2.95,3.05,'dark',.3,.7,.7)
        lantern(4.3,3.2,6.3,4.6);barrel(-1.3,0,5);bush(-2,1)
    elif kind==6:
        rocks(-1,7,-2,3,lambda x,z:max(1,int(6-abs(x-2.5)*.7-max(0,z)*.6+((x*7+z*3)%3)*.6)) if not(1<=x<=3 and z>=1) else 0)
        for x in(1,2,3):
            box(x,0,1,'coal',1,3,.2);box(x,3,1,'stone2',1,1,2)
        for x in(.7,3.8):box(x,0,2.7,'log',.5,3,.5)
        box(.5,3,2.6,'dark',4,.5,.7);lantern(1.3,2,2.7,3);lantern(3.3,2,2.7,3)
        def rail(x,z0,z1):
            for i in range(int((z1-z0)*2)):box(x,0,z0+i*.5,'spruce',1.4,.08,.25)
            for dx in(.2,1.05):box(x+dx,.08,z0,'iron',.12,.1,z1-z0)
        rail(1.8,1.2,11)
        box(1.85,.3,7,'iron',1.3,.15,1.6)
        for dz in(7,8.5):box(1.85,.45,dz,'iron',1.3,.7,.1)
        for dx in(1.85,3.05):box(dx,.45,7,'iron',.1,.7,1.6)
        for z in(7.15,8.1):box(1.95,.18,z,'coal',1.1,.15,.3)
        for i in range(18):box(r.uniform(2,2.6),.45+r.uniform(0,.04),r.uniform(7.2,8),mix('ore','gold','coal'),.45,.35,.45)
        for x,z in((8,2),(11,2),(8,5),(11,5)):post(x,z,8)
        for y in(4,7.6):
            for z in(2,5):box(8,y,z+.3,'log',4,.4,.4)
            for x in(8,11):box(x+.3,y,2,'log',.4,.4,4)
        for k in range(8):
            for x in(8.35,11.35):box(x,.8+k*.85,2.6+k*.3,'spruce',.2,1,.32)
        box(8,8,3.3,'log',4,.45,.45)
        for k in range(20):
            t=k/20*6.2832;box(9.8,8.1+np.sin(t)*.9,3.4+np.cos(t)*.9,'iron',.3,.3,.3)
        box(9.9,2.2,4.3,'iron',.1,6,.1);box(9.4,1.3,3.8,'spruce',1.1,.9,1.1);box(9.35,1.55,3.75,'iron',1.2,.1,1.2)
        stones(9,11,3,5,0,1,['coal']);
        for x,z in((8.9,2.9),(11,2.9),(8.9,5),(11,5)):box(x,0,z,'cobble',.3,1,.3)
        roof(8,12,2,6,8.4+.0,('spruce','dark','spruce'),('spruce','oak')) if False else None
        for m,cx,cz in(('coal',6,8),('ore',8,9),('gold',10,8)):
            for y in range(3):
                for i in range(10-y*3):box(cx+r.uniform(y*.25,1.4-y*.25),y*.35,cz+r.uniform(y*.25,1.4-y*.25),m if r.random()<.7 else 'stone2',.6,.45,.6)
        barrel(5,0,4);barrel(5.1,1,4.1);bush(-2,5)
    elif kind==7:
        rocks(-2,13,-3,3,lambda x,z:max(1,(3-z)+(1 if x in(0,1,2,10,11) else 0)-(1 if x in(5,6) else 0)))
        for x,y,z in((1,1,2.95),(6,0,2.9),(9,1,2.95)):box(x,y,z,'ore',1,.5,.12)
        for x in(-1,1,3):
            box(x,0,3,'spruce',.2,3,.2);box(x,0,4,'spruce',.2,3,.2);box(x+.05,2.8,3,'spruce',.1,.1,1.2)
        box(-1.2,3,3,'oak',4.6,.2,1.3)
        for i in range(9):box(3.25,i*.35,4.25,'oak',.5,.1,.1)
        box(3.25,0,4.25,'spruce',.08,3.2,.08);box(3.7,0,4.25,'spruce',.08,3.2,.08)
        post(10,6,7)
        box(6,6.6,6.3,'log',5.5,.45,.45)
        for i in range(8):box(10.1-i*.28,4.4+i*.3,6.35,'spruce',.35,.4,.3)
        box(11.3,5.6,6.1,'stone2',.8,1,.9)
        box(6.3,3,6.45,'iron',.1,3.6,.1);box(5.8,2,6,'andesite',1.1,1,1.1)
        for x,y,z,m in((0,0,8,'sbrick'),(1.1,0,8,'andesite'),(.5,1,8,'sbrick'),(2.4,0,8.6,'stone'),(5.8,0,8,'andesite'),(7,0,8,'sbrick'),(6.4,1,8,'andesite')):box(x,y,z,m,1,1,1)
        for i in range(45):box(r.uniform(-2,12),0,r.uniform(3,7),mix('cobble','stone','andesite'),r.uniform(.2,.6),r.uniform(.1,.4),r.uniform(.2,.6))
        box(3.6,0,7,'spruce',1.8,.7,.9);box(3.9,.7,7.4,'oak',1.2,.1,.12);box(4.9,.7,7.2,'iron',.35,.2,.5)
        for x in(11,13):
            for z in(8,10):box(x,0,z,'log',.4,2.6,.4)
        for k in range(4):box(10.6,2.6+k*.22,7.6+k*.45,'spruce' if k%2 else 'dark',3.2,.25,.6);box(10.6,2.6+k*.22,10.4-k*.45,'spruce' if k%2 else 'dark',3.2,.25,.6)
        for x in(11,13):
            for z in(8,10):box(x+.05,2.5,z+.05,'dark',.3,.6,.3)
        barrel(11.6,0,8.8);lantern(12.3,1.6,9.6,3.3);lantern(1,2,3.7,3)
    elif kind in(8,9,10):
        def logx(x,y,z,n):
            box(x,y,z,'log',n,.6,.6);box(x+n,y+.07,z+.07,'ring',.04,.46,.46)
        def beast(x,z,y,body,head,w=1.6,h=.9):
            for a in(.1,w-.35):
                for b in(.1,.55):box(x+a,y,z+b,head,.25,.55,.25)
            box(x,y+.55,z,body,w,h,.9);box(x+w-.05,y+1,z+.15,head,.6,.65,.6)
            for b in(.25,.55):box(x+w+.55,y+1.35,z+b,'coal',.04,.12,.12)
        def fence(x0,x1,z0,z1):
            pts={(x,z) for x in range(x0,x1+1) for z in(z0,z1)}|{(x,z) for z in range(z0,z1+1) for x in(x0,x1)}
            for x,z in pts:
                box(x+.4,0,z+.4,'spruce',.2,1.15,.2)
                for q,cond in(((x+1,z),(x+1,z) in pts),((x,z+1),(x,z+1) in pts)):
                    if cond:
                        for y in(.4,.85):
                            box(x+.5,y,z+.45,'spruce',1,.14,.1) if q[0]>x else box(x+.45,y,z+.5,'spruce',.1,.14,1)
    if kind==8:
        W,D=7,6;plinth(W,D)
        house(W,D,3,['oak','oak','spruce'],gaps={(4,1),(4,2),(1,2),(1,3)})
        roof(0,W,0,D,4,('slate','slate','slate2'),('spruce','oak'))
        door(4,D-1);window(1,2,D-1);side_window(W-1,2,2)
        for x in range(-4,16):
            for z in range(8,14):box(x,0,z,'water',1,.12,1)
            box(x,0,7,mix('cobble','mossy','andesite'),1,.4,1)
        for x in(3,6):
            for z in(8,10,12):box(x,0,z,'log',.45,1,.45);box(x+.05,1,z+.05,'dark',.35,.35,.35)
        for z in range(6,13):box(3.4,.6,z,mix('spruce','spruce','oak'),2.7,.2,1)
        box(3.4,0,6,'spruce',2.7,.6,.9)
        def boat(x,z):
            box(x,.1,z,'dark',3,.2,1.4)
            for dz in(0,1.25):box(x,.3,z+dz,'spruce',3,.45,.15)
            for dx in(0,2.85):box(x+dx,.3,z,'spruce',.15,.45,1.4)
            box(x+1.3,.55,z,'oak',.4,.1,1.4);box(x+.5,.75,z+.1,'oak',2.2,.08,.12)
        boat(8,9.5);boat(-2,10.5)
        for x in(8,11,14):box(x,0,2,'spruce',.25,2.8,.25)
        box(8,2.7,2,'spruce',6.25,.15,.2)
        for i in range(12):
            x=8.4+i*.48;box(x,2.2,2.08,'iron',.05,.5,.05);box(x-.08,1.6,2.05,'fish',.22,.62,.1);box(x-.1,1.45,2.06,'fish',.26,.18,.08)
        for x in(8,11):box(x,0,5,'dark',.2,2,.2)
        for i in range(14):box(8+i*.23,.5,5.05,'sack',.04,1.45,.04)
        for y in(.5,.95,1.4,1.93):box(8,y,5.05,'sack',3.2,.05,.05)
        barrel(W,0,3);barrel(W,0,4);barrel(W+1,0,3.5);barrel(5,0.8,11.5);lantern(5.2,2.4,D-.25,3.8);chimney(-1,1,9)
    elif kind==9:
        W,D=7,7;plinth(W,D)
        house(W,D,3,['cobble','cobble','mossy'],gaps={(x,y) for x in(2,3,4) for y in(1,2)})
        roof(0,W,0,D,4,('thatch','thatch','thatch2'),('spruce','oak'))
        for x in(2,3.55):
            box(x,1,D-.7,'spruce',1.45,1.1,.2);box(x,2.05,D-.55,'dark',1.45,.15,.1)
        box(2.6,3.6,D,'dark',1.8,1,.2);box(2.8,3.75,D+.15,'hay',1.4,.7,.2)
        lantern(1.1,2,D-.25,3.8);side_window(W-1,2,2)
        for x in range(8,15):
            for z in range(-1,9):box(x,-0,z,mix('dirt','dirt','gravel','grass'),1,.06,1)
        fence(7,15,-2,9)
        beast(9,1,0,'wool','coal',1.4,1);beast(11.5,3.5,0,'calcite','spruce',1.8,1);box(12,1.2,3.45,'spruce',.7,.6,.06);beast(9,6,0,'pink','pink',1.3,.7)
        for x,z in((12.6,7),(13.5,6.4),(8.6,4)):
            box(x+.1,0,z+.1,'yellow',.08,.25,.08);box(x,.25,z,'calcite',.45,.35,.35);box(x+.35,.55,z+.08,'calcite',.22,.22,.2);box(x+.55,.6,z+.13,'yellow',.1,.08,.1);box(x+.4,.76,z+.14,'red',.12,.1,.08)
        box(12,0,.2,'spruce',2.2,.6,.8);box(12.1,.6,.3,'water',2,.04,.6)
        for p in((-1.6,0,4),(-1.6,0,5),(-1.6,1,4.5),(-2.7,0,4.6),(8.2,0,8)):box(*p,'hay');box(p[0]-.02,p[1]+.45,p[2]-.02,'dark',1.04,.1,1.04)
        box(-1.5,0,7,'spruce',.8,.9,.8);box(-1.45,.9,7.05,'calcite',.7,.05,.7);bush(-2,1)
    elif kind==10:
        W,D=8,6;plinth(W,D)
        for i in range(4):
            y=1+i*.8
            for z in(0,D-1):
                for x0,w in(((0,W),) if z==0 or i>2 else ((0,3),(5,3))):box(x0,y,z,'log',w,.8,1)
            for x in(0,W-1):
                box(x,y,1,'log',1,.8,D-2)
                for z in(0,D-1):box(x-.3 if x==0 else x+1,y+.1,z+.1,'ring',.3,.6,.8)
        roof(0,W,0,D,4.2,('dark','dark','spruce'),('spruce','oak'))
        door(3,D-1,2,2.4)
        for x in(1,6):box(x,2,D,'glass',1,1,.08);box(x-.1,3,D,'dark',1.2,.2,.3);box(x-.1,1.8,D,'dark',1.2,.2,.3);box(x+.45,2,D+.08,'dark',.1,1,.05)
        box(3.75,3.45,D-.05,'ring',.5,.4,.25)
        for sx,dx in((3.4,-1),(4.25,1)):
            box(sx,3.75,D+.05,'calcite',.35,.1,.1)
            for k in range(3):box(sx+(dx*.25*k if dx<0 else .25*k),3.8+k*.18,D+.05,'calcite',.28,.3,.1)
        for x in(10,13.5):
            for z in(1,4):box(x,0,z,'spruce',.25,2.6,.25)
        for z in(1,4):box(10,2.5,z,'spruce',3.75,.15,.2)
        for x,m in((10.4,'hide'),(11.6,'spruce'),(12.6,'hide')):box(x,1.1,1.05,m,.85,1.4,.1)
        for x in(10.6,11.6,12.6):box(x,2.05,4.08,'iron',.05,.5,.05);box(x-.1,1.45,4,'red',.3,.62,.22)
        cx,cz=10.8,8
        for dx,dz in((0,0),(.5,-.2),(1,0),(1.1,.5),(.9,1),(.4,1.2),(-.1,1),(-.2,.5)):box(cx+dx,0,cz+dz,'andesite',.4,.3,.4)
        box(cx+.15,0,cz+.45,'log',.9,.25,.25);box(cx+.45,0,cz+.15,'log',.25,.25,.9);box(cx+.35,.25,cz+.35,'lava',.45,.5,.45);box(cx+.48,.75,cz+.48,'lamp',.2,.3,.2)
        for x,z in((8.8,8),(12.8,8.4)):box(x,0,z,'log',.7,.6,.7);box(x+.05,.6,z+.05,'ring',.6,.04,.6)
        for x in(-2.5,-1.2):box(x,0,6,'spruce',.2,1.6,.2)
        box(-2.5,1.5,6,'spruce',1.5,.12,.2);box(-2.35,.5,6.05,'hay',1.2,.8,.15);box(-1.85,.75,6.2,'red',.3,.3,.05)
        for i in range(3):
            for j in range(3-i):logx(8.2,i*.6,-1+j*.62+i*.31,1.6)
        for x,z in((-3,0),(-3,3),(14,-2)):
            box(x+.35,0,z+.35,'log',.4,2,.4)
            for k,w in enumerate((2,1.6,1.2,.8,.4)):box(x+.55-w/2,1.4+k*.6,z+.55-w/2,'leaves',w,.6,w)
        chimney(W,1,9);lantern(5.3,2.3,D-.45,3.5);barrel(-1.3,0,4)
    elif kind in(11,12,13):
        def canopy(x0,x1,z0,z1,m1,m2):  # навес на столбах со скатом
            for x in(x0,x1-.25):
                box(x,0,z0,'spruce',.25,3.4,.25);box(x,0,z1-.25,'spruce',.25,2.8,.25)
            n=int(z1-z0)+1
            for k in range(n):box(x0-.3,3.3-k*.6/(n-1),z0+k*(z1-z0)/n,m1 if k%2 else m2,x1-x0+.6,.2,(z1-z0)/n+.1)
        def table(x,z,w,d):
            for a in(0,w-.2):
                for b in(0,d-.2):box(x+a,0,z+b,'dark',.2,.8,.2)
            box(x,.8,z,'oak',w,.2,d)
        def vat(x,z,m):
            box(x+.1,0,z+.1,'spruce',1.2,.8,1.2);box(x+.25,.8,z+.25,m,.9,.04,.9)
            for h in(.15,.6):box(x+.06,h,z+.06,'iron',1.28,.1,1.28)
        def rack(x,z,n,items):
            for a in(x,x+n):box(a,0,z,'spruce',.2,2.6,.2)
            box(x,2.5,z,'spruce',n+.2,.15,.2)
            for i,m in enumerate(items):
                w=(n-.3)/len(items);box(x+.3+i*w,1,z+.05,m,w-.15,1.5,.1)
        W,D={11:(8,7),12:(7,6),13:(8,6)}[kind];plinth(W,D)
        walls={11:['oak','oak','spruce'],12:['cobble','andesite','mossy'],13:['calcite','calcite','terra']}[kind]
        house(W,D,3,walls,gaps={(5,1),(5,2),(1,2),(1,3),(2,2),(2,3)})
        roof(0,W,0,D,4,{11:('spruce','spruce','dark'),12:('slate','slate','slate2'),13:('clay','clay','clay2')}[kind],('spruce','oak') if kind==11 else ('calcite','terra'))
        door(5,D-1);window(1.5,2,D-1);side_window(W-1,2,2);chimney(-1,1,9);lantern(4,2.3,D-.3,3.8)
        if kind==11:
            canopy(9,14,0,4,'spruce','dark');table(10,1.2,3,1.4)
            box(10.3,1,1.6,'iron',1.3,.08,.5);box(10.1,1,1.6,'spruce',.25,.35,.5);box(12.1,1,1.5,'log',.5,.35,.9)
            for i in range(5):box(9.2,i*.2,4.6+(i%2)*.12,'oak' if i%2 else 'ring',3.4,.2,1.3)
            for i in range(3):
                for j in range(3-i):box(13,i*.55,4.5+j*.6+i*.3,'log',2,.55,.55);box(15,i*.55+.07,4.57+j*.6+i*.3,'ring',.04,.41,.41)
            # готовая мебель
            box(1,.0,D+2,'spruce',.8,.45,.8);box(1,.45,D+2,'spruce',.8,.9,.15);table(2.6,D+2,1.6,1)
            for a in(.0,1.1):box(-2+a,0,7,'dark',.2,.9,.9);box(-2+a,0,8.3,'dark',.2,.9,.9)
            box(-2,.5,7.45,'oak',1.3,.1,1.3)
            for i in range(40):box(r.uniform(9,13),0,r.uniform(.2,4),'ring',.14,.05,.1)
            barrel(W,0,4);bush(-2,3)
        elif kind==12:
            for x,z,m in((9,0,'water'),(11,0,'dye'),(9,2,'dye'),(11,2,'coal')):vat(x,z,m)
            rack(8.5,5,4,['hide','spruce','hide','dye']);rack(9,7.5,3,['hide','hide','spruce'])
            table(1,D+2,2.4,1.2);box(1.3,1,D+2.2,'hide',1.5,.06,.8);box(2.9,1,D+2.3,'iron',.3,.1,.1)
            box(-2,0,3,'log',1,.8,1);box(-1.95,.8,3.05,'hide',.9,.1,.9)
            for x in(13,14):
                for z in(3,4):box(x,0,z,'log',.6,1.1,.6)
            barrel(W,0,1);barrel(W,0,2);barrel(W+.2,1,1.5);bush(-2,0)
        else:
            canopy(9,13,0,4,'red','wool')
            for a in(9.5,11.6):box(a,0,1,'spruce',.2,2,.2);box(a,0,2.6,'spruce',.2,.8,.2)
            box(9.5,1.9,1,'spruce',2.3,.2,.2);box(9.5,.7,2.6,'spruce',2.3,.2,.2)
            for i in range(9):box(9.8+i*.2,.9,1.05,'calcite',.05,1,.05)
            box(9.7,.9,1.1,'blue',1.9,.5,.08);box(9.5,.9,1,'spruce',.2,.2,1.8);box(11.6,.9,1,'spruce',.2,.2,1.8)
            for x,m in((12.3,'red'),(8.7,'green')):box(x,0,3,'oak',.7,.4,.7);box(x+.1,.4,3.1,m,.5,.45,.5)
            for i,m in enumerate(('red','blue','green','yellow','purple')):vat(-4+(i%2)*1.6,1+i*1.4,m)
            for z,cols in((6,('red','wool','blue','yellow')),(8.5,('purple','green','wool','red'))):rack(8.5,z,5,list(cols))
            table(1,D+2,3,1.1)
            for i,m in enumerate(('red','wool','blue','purple')):
                for j in range(2):box(1.15+i*.7,1+j*.25,D+2.1,m,.55,.25,.9)
            fence_x=None
            for x,z in((14.5,1),(14.5,3),(14.5,5)):box(x,0,z,'sack',.8,.7,.8);box(x+.05,.7,z+.05,'wool',.7,.35,.7)
            barrel(W,0,2)
    elif kind in(14,15,16):
        def table(x,z,w,d,y=0):
            for a in(0,w-.2):
                for b in(0,d-.2):box(x+a,y,z+b,'dark',.2,.8,.2)
            box(x,y+.8,z,'oak',w,.2,d)
    if kind==14:  # артель: каменный низ, леса, кран
        W,D=8,7;plinth(W,D)
        house(W,D,2,['sbrick','sbrick','andesite','cracked'],gaps={(4,1),(4,2),(1,2)})
        house(W,D,2,['oak','oak','spruce'],y0=3,gaps={(x,y) for x in(2,5) for y in(3,4)})
        roof(0,W,0,D,5,('slate','slate','slate2'),('spruce','oak'))
        door(4,D-1);window(1,2,D-1);window(2,3,D-1);window(5,3,D-1);chimney(-1,1,10)
        for x in(9,12):
            for z in(1,5):box(x,0,z,'oak',.2,6.9,.2)
        for y in(2,4,6):
            box(9,y-.2,1,'spruce',3.2,.2,4.2)
            for z in(1,5):box(9,y+.7,z,'oak',3.2,.1,.15)
        for i in range(17):box(12.3,i*.35,3,'oak',.1,.1,.7)
        for z in(3,3.6):box(12.3,0,z,'spruce',.1,6,.1)
        box(12,0,3,'spruce',.4,.1,.7)
        box(12,6,1,'log',.45,3,.45);box(12,8.6,1,'log',.45,.45,5);box(12.17,4.5,5.6,'iron',.1,4.1,.1);box(11.7,3.7,5.2,'sbrick',1,.8,.9)
        for x,z,m in((9,7,'sbrick'),(10.1,7,'brick'),(11.2,7,'andesite')):
            for j in range(3 if m!='andesite' else 2):box(x,j*.5,z,m,1,.5,1.4)
        table(1,D+2,2.6,1.3);box(1.2,1,D+2.2,'calcite',1.6,.04,.9);box(3,1,D+2.4,'iron',.4,.1,.12)
        for i in range(5):box(-2,i*.2,3+(i%2)*.1,'oak' if i%2 else 'ring',1.2,.2,3)
        lantern(3,2.2,D-.3,2.75);barrel(W,0,4)
    elif kind==15:  # лекарня: белые стены, аптекарский огород
        W,D=9,6;plinth(W,D)
        house(W,D,3,['calcite','calcite','calcite','terra'],gaps={(4,1),(4,2),(1,2),(1,3),(7,2),(7,3)})
        roof(0,W,0,D,4,('spruce','spruce','oak'))
        door(4,D-1);window(1,2,D-1);window(7,2,D-1);side_window(W-1,2,2);chimney(W,1,9)
        box(3.9,3.45,D-.3,'calcite',1.2,.8,.35);box(4.35,3.55,D+.05,'red',.3,.6,.03);box(4.2,3.7,D+.06,'red',.6,.3,.03)
        lantern(3.1,2.3,D-.3,3.8)
        for bx,bz in((-3,8),(0,8),(6,8),(9,8),(11,1),(11,4)):
            box(bx,0,bz,'spruce',2.4,.25,2);box(bx+.15,.25,bz+.15,'dirt',2.1,.05,1.7)
            col=r.choice(['red','yellow','blue','purple','calcite'])
            for i in range(4):
                for j in range(3):
                    x,z=bx+.3+i*.5,bz+.3+j*.55;h=r.uniform(.2,.6)
                    box(x,.3,z,'azalea',.22,h,.22);box(x+.04,.3+h,z+.04,col,.14,.14,.14)
        for x in(10.5,13.5):box(x,0,6.5,'spruce',.2,2.4,.2)
        box(10.5,2.3,6.5,'spruce',3.2,.15,.2)
        for i in range(7):box(10.9+i*.38,1.9,6.55,'iron',.04,.4,.04);box(10.8+i*.38,1.35,6.5,'leaves' if i%3 else 'purple',.24,.55,.2)
        box(-2.5,0,3,'spruce',1.6,.45,.6);box(-2.5,.45,3,'spruce',1.6,.7,.12);box(-2.45,.45,3.15,'calcite',1.5,.12,.4);barrel(-1.3,0,5);bush(-2,0)
    elif kind==16:  # башня алхимика
        stones(0,6,0,6,0,1,['sbrick','cracked','mossy'])
        for y in range(1,11):
            for x in range(6):
                for z in range(6):
                    if (x in(0,5) or z in(0,5)) and not((x in(0,5)) and (z in(0,5))) and not(z==5 and x in(2,3) and y<3):
                        box(x,y,z,mix('cobble','andesite','mossy') if y<4 else mix('sbrick','sbrick','cracked'))
        for x in(-.2,5.2):
            for z in(-.2,5.2):box(x,0,z,'log',1,11,1)
        for y in(3.8,7.8):box(-.3,y,5.6,'dark',6.6,.4,.5);box(5.6,y,-.3,'dark',.5,.4,6.6)
        door(2,5,2,2)
        for y in(5,8.5):
            box(2.5,y,6,'potion',1,1.4,.06);box(2.3,y-.25,6,'sbrick',1.4,.25,.35);box(2.3,y+1.4,6,'dark',1.4,.25,.35);box(2.95,y,6.06,'dark',.1,1.4,.04)
            box(6,y,2.5,'potion',.06,1.4,1);box(6,y-.25,2.3,'sbrick',.35,.25,1.4);box(6,y+1.4,2.3,'dark',.35,.25,1.4)
        for i in range(11):
            y=11+i*.6;a=-1+i*.38
            if 6-2*a<=0:break
            box(a,y,a,mix('vroof','vroof','vroof2'),6-2*a,.6,6-2*a)
        box(2.7,17,2.7,'iron',.6,.5,.6);box(2.85,17.5,2.85,'iron',.3,1,.3);box(2.7,18.5,2.7,'potion',.6,.6,.6)
        lantern(1,2.4,5.6,3.8);lantern(4.1,2.4,5.6,3.8)
        for x in(8,9.3,10.6):
            box(x,0,3,'iron',.9,.8,.9);box(x+.1,.8,3.1,'potion' if x<9 else('purple' if x<10 else 'blue'),.7,.05,.7)
        table(8,6,3,1)
        for i,m in enumerate(('potion','red','purple','blue','yellow')):box(8.25+i*.55,1,6.35,m,.25,.35,.25);box(8.32+i*.55,1.35,6.42,'calcite',.11,.2,.11)
        for x,z in((-3,6),(-2,8),(-3.5,9)):box(x+.3,0,z+.3,'calcite',.3,.5,.3);box(x,.5,z,'red' if x<-2.5 else 'vroof2',.9,.35,.9)
        for i in range(25):
            y=r.uniform(.5,6);box(r.uniform(.8,1.6),y,6,mix('leaves','azalea'),.3,.3,.12)
        bush(-2,1)
    elif kind in(17,18,19):
        def crate(x,y,z,m):
            box(x,y,z,'spruce',.9,.7,.9);box(x+.1,y+.7,z+.1,m,.7,.15,.7)
        def banner(x,y,z,m):
            box(x-.1,y+2,z,'dark',1,.15,.15);box(x,y,z+.02,m,.8,2,.08);box(x+.3,y+.9,z+.1,'yellow',.2,.35,.03)
        def pyramid(x0,x1,z0,z1,y,m):
            i=0
            while x1-x0-2*i>0:
                dz=max(.6,z1-z0-2*i);box(x0+i,y+i*.55,(z0+z1-dz)/2,m,x1-x0-2*i,.55,dz);i+=1
    if kind==17:  # лавка с конюшней и повозкой
        W,D=8,6;plinth(W,D)
        house(W,D,2,['cobble','andesite','sbrick'],gaps={(x,y) for x in(2,3,4,5) for y in(2,)})
        house(W,D,2,['calcite','calcite','terra'],y0=3,gaps={(x,y) for x in(2,5) for y in(3,4)})
        roof(0,W,0,D,5,('clay','clay','clay2'))
        window(2,3,D-1);window(5,3,D-1);side_window(W-1,3,2);chimney(-1,1,10)
        for i in range(12):box(1+i*.5,2.9-.0,D,'blue' if i%2 else 'calcite',.5,.18,1.7)
        for x in(1,6.8):box(x,0,D+1.5,'spruce',.2,2.95,.2)
        box(1.5,0,D+.5,'spruce',4.8,.9,.8);box(1.4,.9,D+.4,'oak',5,.15,1)
        for i,m in enumerate(('red','yellow','bread','green','purple','fish')):box(1.6+i*.78,1.05,D+.6,m,.55,.3,.55)
        lantern(7.3,2.3,D-.3,2.75)
        for x,z in((9,0),(13,0),(9,4),(13,4)):box(x,0,z,'log',.35,2.8,.35)
        box(8.8,2.7,-.2,'thatch',4.8,.3,4.8);box(9.3,3,.3,'thatch2',3.8,.3,3.8)
        for a in(10.1,11.7):
            for b in(1.3,2.1):box(a-.6,0,b,'dark',.25,.8,.25)
        box(9.4,.8,1.3,'dye',2,.8,1.05);box(11.1,1.3,1.55,'dye',.5,1,.55);box(11.3,2,1.55,'dye',.9,.45,.55);box(11.1,1.5,1.75,'coal',.15,.8,.15)
        box(9,0,3.1,'hay',1.2,.8,.8)
        box(10,.6,7.5,'oak',3,.2,1.7)
        for z in(7.35,9.2):
            for x in(10.1,12):box(x,0,z,'dark',.85,.85,.15)
        for p,m in(((10.1,.8,7.6),'red'),((11.1,.8,7.8),'yellow'),((12,.8,7.6),'sack'),((10.6,1.5,7.7),'green')):crate(*p,m)
        box(13,.7,8.2,'spruce',1.8,.12,.12);box(14.7,0,8.2,'spruce',.12,.8,.12)
        crate(-1.4,0,5,'fish');crate(-1.4,.85,5,'bread');barrel(-1.4,0,3.8);bush(-2,1)
    elif kind==18:  # ратуша с часовой башней
        W,D=13,7;plinth(W,D)
        house(W,D,4,['sbrick','sbrick','sbrick','cracked','andesite'],gaps={(6,1),(6,2),(6,3)})
        house(W,D,3,['calcite','calcite','terra'],y0=5,gaps={(x,y) for x in(2,10) for y in(5,6)})
        roof(0,W,0,D,8,('slate','slate','slate2'))
        for y in(1,2,3,4,5,6,7,8,9,10,11,12,13):
            box(4.5,y,D-1,mix('sbrick','sbrick','andesite'),4,1,1.8)
        for x in(4.3,8.2):box(x,1,D+.7,'log',.5,13,.5)
        for y in(4.8,9,13.6):box(4.2,y,D+.7,'dark',4.6,.4,.5)
        box(5.5,1,D+.8,'spruce',2,2.8,.15);box(6.45,1,D+.95,'dark',.1,2.8,.04);box(5.2,3.8,D+.8,'dark',2.6,.4,.5)
        box(5.4,10.4,D+.8,'calcite',2.2,2.2,.15);box(6.44,11.45,D+.95,'coal',.12,.9,.04);box(6.45,11.45,D+.96,'coal',.7,.12,.04)
        box(5.9,6,D+.8,'glass',1.2,2,.1);box(5.7,8,D+.8,'dark',1.6,.25,.3)
        pyramid(4,9,D-1.6,D+1.6,14,'slate')
        box(6.35,15.6,D-.15,'iron',.3,1.6,.3);box(6.65,16.5,D-.05,'red',1.1,.6,.08)
        for x in(2,10):window(x,2,D-1);window(x,5.5,D-1)
        for z in(1,4):side_window(W-1,2,z);side_window(W-1,5.5,z)
        banner(3.2,1.5,D,'red');banner(9,1.5,D,'red')
        for i in range(3):box(4.5-i*.3,.5-i*.25,D+.8+i*.5,'sbrick',4+i*.6,.5-i*.0 if i<2 else .25,.6)
        lantern(4.9,2.6,D+.75,4.8);lantern(7.1,2.6,D+.75,4.8);chimney(W,1,13);bush(-1.5,D);bush(14,D)
    elif kind==19:  # вышка на каменном основании
        stones(0,5,0,5,0,4,['cobble','mossy','andesite','sbrick'])
        for x in(.1,4.1):
            for z in(.1,4.1):box(x,4,z,'log',.8,8,.8)
        for y in(6,8.5):
            for a in(.2,4.5):box(.1,y,a,'spruce',4.8,.3,.3);box(a,y,.1,'spruce',.3,.3,4.8)
        for y in range(4,12):box(1.1+(y-4)*.33,y,4.7,'dark',.45,1.05,.2)
        for i in range(30):box(2.1,i*.4,5.2,'oak',.8,.1,.1)
        for x in(2.05,2.85):box(x,0,5.2,'spruce',.1,12,.1)
        box(2,3.8,4.9,'spruce',1,.15,.4);box(2,11.8,4.9,'spruce',1,.15,.4)
        box(-1,12,-1,'spruce',7,.4,7)
        for i in range(8):
            for x,z in((-1+i*.93,-1),(-1+i*.93,5.7),(-1,-1+i*.93),(5.7,-1+i*.93)):box(x,12.4,z,'oak',.3,.9,.3)
        for a in(-1,5.7):box(-1,13.2,a,'dark',7,.2,.3);box(a,13.2,-1,'dark',.3,.2,7)
        for x in(-.6,5.2):
            for z in(-.6,5.2):box(x,12.4,z,'log',.4,3.2,.4)
        pyramid(-1.5,6.5,-1.5,6.5,15.6,'clay')
        box(2.35,17.8,2.35,'iron',.3,1.6,.3);box(2.65,18.7,2.45,'blue',1.3,.6,.08)
        banner(1,1.5,5,'blue');lantern(4,13,5.3,15.6)
        for x in range(7,12):
            box(x,0,5,'spruce',.3,1.6+(x%2)*.15,.3);box(x,.8,5.05,'spruce',1,.15,.15)
        for x,z in((8,7),(9.5,8)):box(x+.3,0,z,'spruce',.2,1.4,.2);box(x,.7,z,'hay',.8,.9,.4);box(x+.2,1.6,z,'hay',.4,.4,.4)
        barrel(-1.5,0,3);barrel(-1.5,0,2);bush(-2,5)
    elif kind in(20,21,22,23,24,25):
        stonemix=['sbrick','sbrick','sbrick','cracked','andesite','mossy']
        def walls(x0,x1,z0,z1,y0,y1,skip=lambda x,y,z:False):
            for y in range(y0,y1):
                for x in range(x0,x1):
                    for z in range(z0,z1):
                        if (x in(x0,x1-1) or z in(z0,z1-1)) and not skip(x,y,z):box(x,y,z,mix(*stonemix) if y>y0 else mix('cobble','mossy'))
        def teeth(x0,x1,z0,z1,y):
            box(x0-.25,y-.35,z1,'sbrick',x1-x0+.5,.35,.25);box(x1,y-.35,z0-.25,'sbrick',.25,.35,z1-z0+.25)
            for x in range(x0,x1,2):box(x,y,z0,mix(*stonemix));box(x,y,z1-1,mix(*stonemix))
            for z in range(z0,z1,2):box(x0,y,z,mix(*stonemix));box(x1-1,y,z,mix(*stonemix))
        def spire(x,z,w,y,m):
            i=0
            while w+1-2*i*.5>0:
                d=w+1-i;box(x-.5+i*.5,y+i*.55,z-.5+i*.5,m if i%3 else 'dark',d,.55,d);i+=1
            top=y+i*.55;box(x+w/2-.1,top,z+w/2-.1,'iron',.2,1.3,.2);box(x+w/2+.1,top+.7,z+w/2-.05,'red',1,.5,.08)
        def flag(x,y,z,m):
            box(x-.1,y+2.6,z,'dark',1.2,.18,.2);box(x,y,z+.02,m,1,2.6,.08);box(x+.35,y+1.2,z+.1,'yellow',.3,.6,.03)
        def slit(x,y,z):box(x+.38,y,z,'coal',.24,1.2,.05)
        def tower(x,z,w,h,roofm='slate'):
            walls(x,x+w,z,z+w,0,h)
            for y in(h*.4,h*.75):slit(x+w//2,y,z+w);box(x+w,y,z+w//2+.38,'coal',.05,1.2,.24)
            box(x-.2,h-.5,z-.2,'sbrick',w+.4,.5,w+.4);teeth(x,x+w,z,z+w,h)
            for a in(x+.2,x+w-.5):
                for b in(z+.2,z+w-.5):box(a,h,b,'log',.3,2.2,.3)
            spire(x,z,w,h+2.2,roofm)
        def curtain(x0,x1,z0,z1,h,gate=None):
            walls(x0,x1,z0,z1,0,h,(lambda x,y,z:gate and gate[0]<=x<gate[1] and y<4))
            teeth(x0,x1,z0,z1,h)
        def gatehouse(x,z):  # решётка и арка
            for i in range(4):box(x+i+.45,1.8,z+.5,'iron',.14,2.2,.14)
            for y in(2.3,3.2):box(x,y,z+.55,'iron',4,.14,.1)
            box(x,3.5,z+.9,'sbrick',.7,.5,.25);box(x+3.3,3.5,z+.9,'sbrick',.7,.5,.25);box(x,4,z+.9,'dark',4,.4,.3)
    if kind==20:  # казармы
        W,D=13,7;plinth(W,D)
        house(W,D,3,stonemix,gaps={(6,1),(6,2),(2,2),(2,3),(10,2),(10,3)})
        roof(0,W,0,D,4,('slate','slate','slate2'),('spruce','oak'))
        door(5.5,D-1,2,2);window(2,2,D-1);window(10,2,D-1);side_window(W-1,2,2);chimney(-1,1,10)
        flag(3.6,1,D,'blue');flag(8.4,1,D,'blue');lantern(5,2.6,D-.3,3.8);lantern(8,2.6,D-.3,3.8)
        tower(14,0,4,9,'clay')
        for x in range(-2,19):
            box(x,0,13,'spruce',.3,1.4,.3);box(x,.9,13.05,'spruce',1,.15,.15) if x<18 else None
        for x in(1,3.5,6):
            box(x+.3,0,9.5,'spruce',.2,1.5,.2);box(x,.8,9.5,'hay',.8,.9,.4);box(x+.2,1.7,9.5,'hay',.4,.4,.4);box(x-.3,1.3,9.6,'spruce',1.4,.15,.15)
        for x in(9,12.5):box(x,0,9,'spruce',.2,2,.2)
        box(9,1.4,9,'spruce',3.7,.15,.2)
        for i in range(6):box(9.4+i*.52,0,9.2,'spruce',.1,1.9,.08);box(9.34+i*.52,1.9,9.18,'iron',.22,.4,.12)
        barrel(-1.3,0,8);barrel(-1.3,0,9);bush(-2,1)
    elif kind==21:  # замок
        tower(-2,-2,5,11);tower(17,-2,5,11)
        walls(3,17,-1,0,0,7);teeth(3,17,-1,0,7)
        for z in range(3,13):
            for x in(-1,19):
                for y in range(7):box(x,y,z,mix(*stonemix))
                if z%2:box(x,7,z,mix(*stonemix))
        # донжон
        walls(5,15,1,8,0,14,lambda x,y,z:False);teeth(5,15,1,8,14)
        roof(6,14,2,7,14,('clay','clay','clay2'),('sbrick','andesite'))
        for y in(8,11):
            for x in(7,9.5,12):box(x,y,8,'glass',1,1.6,.08);box(x-.15,y+1.6,8,'sbrick',1.3,.3,.3);box(x-.15,y-.25,8,'sbrick',1.3,.25,.35);box(x+.45,y,8.06,'dark',.1,1.6,.04)
        flag(7,4,8,'red');flag(12,4,8,'red');door(9,7,2,3)
        curtain(3,17,13,14,7,gate=(8,12));gatehouse(8,13)
        tower(-2,13,5,10);tower(17,13,5,10)
        flag(4.5,2.5,14,'red');flag(14.5,2.5,14,'red');lantern(7,3,13.6,4.6) if False else None
        for x in(7.2,12.2):box(x,0,14,'sbrick',.6,1.2,.6);box(x+.1,1.2,14.1,'lamp',.4,.5,.4)
    elif kind==22:  # колодец
        stones(0,4,0,4,0,1,['cobble','mossy','andesite'])
        for x in range(4):
            for z in range(4):
                if x in(0,3) or z in(0,3):box(x,1,z,mix('sbrick','mossy','cracked'),1,.8,1)
        box(1,1,1,'water',2,.4,2)
        for x in(0,3.6):
            for z in(0,3.6):box(x,1.8,z,'log',.4,2.8,.4)
        box(0,3.6,1.85,'spruce',4,.3,.3);box(0,3.6,.2,'spruce',.3,.3,3.6);box(3.7,3.6,.2,'spruce',.3,.3,3.6);box(1.95,2.3,1.95,'iron',.1,1.3,.1);box(1.6,1.6,1.6,'spruce',.8,.8,.8);box(1.55,1.9,1.55,'iron',.9,.1,.9)
        for i in range(5):box(-.6+i*.55,4.6+i*.45,-.6+i*.55,'clay' if i%2 else 'clay2',5.2-i*1.1,.45,5.2-i*1.1)
        box(1.85,6.85,1.85,'dark',.3,.8,.3);lantern(2.6,2.7,3.0,3.6) if False else None
        for x,z in((-2,0),(5,1),(-1,5),(4,5)):bush(x,z)
        barrel(4.3,0,3);box(-1.6,0,2.5,'spruce',.8,.6,.8);box(-1.5,.6,2.6,'water',.6,.05,.6)
    elif kind==23:  # рынок
        for x in range(-2,15):
            for z in range(-1,11):box(x,0,z,mix('cobble','andesite','sbrick','gravel'),1,.12,1)
        for n,(x,z,m) in enumerate(((0,0,'red'),(5,0,'blue'),(10,0,'green'),(0,6,'yellow'),(10,6,'purple'))):
            for a in(0,3.3):
                box(x+a,0,z,'spruce',.25,3.3,.25);box(x+a,0,z+2.5,'spruce',.25,2.7,.25)
            for i in range(7):
                for k in range(4):box(x-.25+i*.57,3.2-k*.2,z-.2+k*.75,m if i%2 else 'wool',.57,.22,.8)
            box(x+.3,0,z+1.7,'spruce',3,.9,.8);box(x+.2,.9,z+1.6,'oak',3.2,.15,1)
            g=(('bread','red','yellow'),('fish','fish','iron'),('leaves','red','yellow'),('purple','blue','calcite'),('hide','spruce','sack'))[n]
            for i in range(5):box(x+.4+i*.58,1.05,z+1.75,g[i%3],.42,.25+.1*(i%2),.6)
            box(x+.4,0,z+.4,'spruce',.8,.7,.8);box(x+1.4,0,z+.5,'sack',.7,.8,.7)
        box(6,0,6.5,'sbrick',2,.6,2);box(6.6,.6,7.1,'sbrick',.8,2,.8);box(6.3,2.6,6.8,'sbrick',1.4,.3,1.4);box(6.75,2.9,7.25,'lamp',.5,.6,.5)
        barrel(4,0,7);barrel(8.8,0,8);barrel(4.2,0,8.2)
    elif kind==24:  # часовня
        W,D=7,10;stones(0,W,0,D,0,1,['cobble','mossy','sbrick'])
        walls(0,W,0,D,1,6,lambda x,y,z:(z==D-1 and x==3 and y<4))
        roof(0,W,0,D,6,('slate','slate','slate2'),('calcite','calcite','sbrick'))
        for z in(1,4,7):
            box(W,1,z,'sbrick',.6,4,.8);box(W+.6,1,z,'sbrick',.4,2,.8)
        for z in(2.5,5.5):box(W,2,z,'blue',.07,2.2,1);box(W,4.2,z+.2,'red',.07,.5,.6);box(W,1.75,z-.1,'sbrick',.3,.25,1.2)
        door(3,D-1,1,3)
        for x,m in((1,'blue'),(5,'red')):box(x,2,D,m,1,2,.07);box(x+.2,4,D,'yellow',.6,.5,.07);box(x-.1,1.7,D,'sbrick',1.2,.3,.3)
        walls(-4,0,6,10,0,12);box(-4.2,11.6,5.8,'sbrick',4.4,.5,4.4)
        for x in(-3.8,-.5):
            for z in(6.2,9.5):box(x,12,z,'log',.3,2.5,.3)
        box(-3.8,14.2,7.85,'dark',3.6,.3,.3);box(-2.1,13.4,7.9,'iron',.2,.8,.2);box(-2.5,12.6,7.5,'gold',1,.85,1)
        spire(-4,6,4,14.5,'slate')
        slit(-3,5,10);slit(-3,8,10);lantern(2,2.6,D-.3,4) if False else None
        for x,z in((10,2),(12,2),(10,5),(12,5),(10,8)):box(x,0,z,'andesite',.8,1,.25);box(x-.1,0,z+.3,'dirt',1,.15,1.3);box(x+.3,.15,z+1,mix('red','yellow','calcite'),.18,.25,.18)
        for x in range(9,15):box(x,0,10.5,'spruce',.2,1,.2);box(x,.6,10.55,'spruce',1,.12,.1) if x<14 else None
        bush(8,11);bush(-3,2)
    elif kind==25:  # стена с воротами
        curtain(0,16,2,5,7,gate=(6,10));gatehouse(6,4)
        tower(-5,1,5,11,'clay');tower(16,1,5,11,'clay')
        flag(3,2.5,5,'red');flag(12,2.5,5,'red')
        for x in(5,10.4):box(x,0,5,'sbrick',.6,1.6,.6);box(x+.1,1.6,5.1,'lamp',.4,.5,.4)
        for x in range(6,10):
            for z in range(-1,12):box(x,0,z,mix('gravel','cobble','dirt'),1,.06,1)
        for p in((-4,0,7),(-3,0,8),(18,0,7)):bush(p[0],p[2])
    elif kind==0:
        W,D=9,7
        stones(0,W,0,D,0,1,['cobble','cobble','mossy','andesite'])
        for x in range(W):box(x,0,D,mix('sbrick','cobble','mossy'),1,.5,1)
        for z in range(D):box(W,0,z,mix('sbrick','cobble','mossy'),.5,.5,1)
        for y in range(1,5):
            for x in range(W):
                for z in(0,D-1):
                    if not(z==D-1 and x==4 and y<3) and not(z==D-1 and x in(1,7) and y in(2,3)):box(x,y,z,mix('calcite','calcite','calcite','terra'))
            for z in range(1,D-1):
                for x in(0,W-1):
                    if not(x==W-1 and z==3 and y in(2,3)):box(x,y,z,mix('calcite','calcite','terra'))
        for x in(0,2,6,8):box(x,1,D-.7,'log',1,4,1)
        for z in(0,2,4):box(W-.7,1,z,'log',1,4,1)
        box(W-.7,1,D-1,'log',1,4,1)
        for y in(1,4.7):box(0,y,D-.75,'dark',W,.3,1) if y>2 else None
        box(0,4.7,D-.6,'log',W+.4,.55,1);box(W-.6,4.7,0,'log',1,.55,D+.4)
        for x in range(0,W,2):box(x+.3,4.4,D+.3,'dark',.4,.35,.3)
        roof(0,W,0,D,5)
        window(1,2,D-1);window(7,2,D-1);side_window(W-1,2,3)
        # крыльцо
        box(4,1,D-.8,'spruce',1,2,.2);box(4.7,2,D-.6,'iron',.12,.12,.1);box(3,0,D,'sbrick',3,.5,1.2)
        for x in(3,5.75):box(x,.5,D+.9,'log',.25,3,.25)
        for i,(yy,zz) in enumerate(((3.9,D-.3),(3.65,D+.2),(3.4,D+.7))):box(2.8,yy,zz,'dark' if i==2 else 'slate',3.4,.3,.55)
        lantern(5.2,2.5,D+.3,3.7)
        chimney(W,1,11)
        for i in range(26):
            y=r.uniform(1,3.8);box(r.uniform(-.1,.8),y,D-.0,mix('leaves','azalea'),.3,.3,.12)
        for x in(-1,9,10):bush(x,D+1 if x<0 else D-1)
        for i in range(3):
            for j in range(3-i):box(-1.6,j*0+i*.55,1+j*.6+i*.3,'log',1.5,.55,.6)
        barrel(W,0,D-2.2);barrel(W+1,0,D-2)
        for x in list(range(-2,3))+list(range(6,12)):
            box(x+.4,0,D+3,'spruce',.2,1,.2)
            if x not in(2,11):box(x+.5,.6,D+3.05,'spruce',1,.15,.1)
        lantern(6.0,1.12,D+2.6,1.6) if False else box(6.33,1,D+2.93,'lamp',.34,.4,.34)
    elif kind==1:
        W,D=11,8
        stones(0,W,0,D,0,1,['sbrick','sbrick','cracked','andesite','mossy'])
        for x in range(W):box(x,0,D,mix('sbrick','cracked'),1,.5,1)
        # жилая часть слева
        for y in range(1,5):
            m=['cobble','mossy','andesite'] if y<3 else ['sbrick','sbrick','cracked']
            for x in range(5):
                for z in(0,D-1):
                    if not(z==D-1 and x==2 and y in(2,3)):box(x,y,z,r.choice(m))
            for z in range(1,D-1):box(0,y,z,r.choice(m));box(4,y,z,r.choice(m))
        for x in(0,4):box(x,1,D-.7,'log',1,4,1)
        window(2,2,D-1);box(-.1,4.7,D-.6,'log',5.3,.55,1)
        roof(0,5,0,D,5)
        # открытая мастерская
        for x in range(5,11):
            for y in range(1,5):box(x,y,0,mix('sbrick','sbrick','cracked','andesite'))
        for x,z in((5.2,3),(10,3)):
            box(x-.1,1,z-.1,'sbrick',1.2,.6,1.2);box(x+.15,1.6,z+.15,'log',.7,2.8,.7)
            box(x-.3,3.9,z+.25,'dark',.45,.5,.5);box(x+.85,3.9,z+.25,'dark',.45,.5,.5)
        box(5,4.4,3,'log',6,.55,1);box(10,4.4,0,'log',1,.55,4);box(5,4.4,0,'log',5,.55,1)
        for k in range(5):
            box(5,4.95+(4-k)*.16,k,mix('slate','slate2') if k<4 else 'dark',6.4,.25,1.05)
            if k<4:box(10,4.9,k,'dark',.6,(4-k)*.16+.1,.6)
        for x in(10.9,5.0):
            for z in(4,5,6,7):box(x,1,z,'oak' if x>6 and z!=5 else 'spruce',.15,.8,.15) if x>6 else None
        box(10.9,1.5,4,'oak',.12,.15,3.2)
        # горн
        stones(5,8,1,3,1,3,['brick','brick','cobble'])
        box(5.6,1.3,3,'lava',1.6,.9,.12)
        for i in range(5):box(5.6+i*.38,1.3,3.1,'iron',.08,.9,.08)
        box(5,3,1,'brick',3,.5,2.3);stones(6,7,1,2,3,11,['brick','brick','brick','andesite']);box(5.9,11,.9,'sbrick',1.2,.3,1.2)
        box(6.25,11.3,1.3,'coal',.5,.15,.4)
        # наковальня
        box(8.2,1,5,'log',.8,.6,.8);box(8.3,1.6,5.2,'iron',.6,.15,.4);box(8.42,1.75,5.27,'iron',.36,.2,.26);box(8.05,1.95,5.1,'iron',1.1,.3,.6)
        # корыто, точило, уголь, стойка с оружием
        box(5.2,1,6,'spruce',1.6,.65,.9);box(5.35,1.65,6.12,'water',1.3,.05,.66)
        for x in(9.2,10.0):box(x,1,2,'dark',.15,1,.5)
        box(9.35,1.35,2.05,'andesite',.65,.9,.4)
        for i in range(14):box(r.uniform(8,9.6),1+r.uniform(0,.15),r.uniform(1,1.8),'coal',.45,.4,.45)
        box(7.6,3.3,1,'dark',2.4,.2,.2)
        for x in(7.8,8.5,9.2):box(x,2,1,'iron',.14,1.3,.1);box(x-.12,2.2,1,'dark',.38,.14,.16)
        lantern(8.6,3.2,3,4.4)
        barrel(11,0,6);barrel(11,0,5);barrel(11,1,5.6)
        box(1,4.2,D,'iron',.1,.1,1);box(.75,3.3,D+.8,'spruce',.6,.9,.15);box(1,4.2,D+.8,'iron',.1,.1,.2)
        for i in range(30):box(r.uniform(-.1,1),r.uniform(1,4),D,mix('leaves','azalea'),.28,.28,.12)
        bush(-1,D);bush(-2,2)
    return B
def grounded(B):
    a=np.array([b[:6] for b in B],float);seen=a[:,1]<=0.001;front=np.where(seen)[0].tolist()
    while front:
        i=front.pop();t=(a[:,:3]<=a[i,3:]+.02).all(1)&(a[:,3:]>=a[i,:3]-.02).all(1)&~seen
        seen|=t;front+=np.where(t)[0].tolist()
    return [(B[i][6],B[i][:3]) for i in np.where(~seen)[0]]
def noise(a,b,s):
    v=np.sin(a*127.1+b*311.7+s*74.7)*43758.5453;return v-np.floor(v)
def render(B,W=1500,H=1250):
    P=lambda x,y,z:((x-z)*.866,(x+z)*.5-y)
    pts=np.array([P(x,y,z) for b in B for x in b[0:4:3] for y in b[1:5:3] for z in b[2:6:3]])
    lo,hi=pts.min(0),pts.max(0);a=min((W-40)/(hi[0]-lo[0]),(H-40)/(hi[1]-lo[1]));off=np.array([W/2,H/2])-(lo+hi)/2*a
    img=np.zeros((H,W,3))+(198,222,240);zb=np.full((H,W),-1e9)
    for b in B:
        x0,y0,z0,x1,y1,z1,m=b;col,tex=M[m]
        c=np.array([P(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)])*a+off
        u0,v0=np.maximum(np.floor(c.min(0)).astype(int),0);u1=min(int(c[:,0].max())+2,W);v1=min(int(c[:,1].max())+2,H)
        if u1<=u0 or v1<=v0:continue
        X,Y=np.meshgrid(np.arange(u0,u1)+.5,np.arange(v0,v1)+.5);u=(X-off[0])/(.866*a);s=(Y-off[1])/a
        for face,shade in(('t',1.08),('z',.86),('x',.66)):
            if face=='t':
                t=2*(s+y1);x=(t+u)/2;z=(t-u)/2;y=np.full_like(x,y1);p,q=x,z
                ok=(x>=x0)&(x<=x1)&(z>=z0)&(z<=z1)
            elif face=='x':
                x=np.full_like(u,x1);z=x1-u;y=(x+z)/2-s;p,q=z,y;ok=(z>=z0)&(z<=z1)&(y>=y0)&(y<=y1)
            else:
                z=np.full_like(u,z1);x=u+z1;y=(x+z)/2-s;p,q=x,y;ok=(x>=x0)&(x<=x1)&(y>=y0)&(y<=y1)
            d=x+y+z;sub=zb[v0:v1,u0:u1];ok&=d>sub
            if not ok.any():continue
            i=np.floor(p*16+1e-4);j=np.floor(q*16+1e-4);f=.9+.2*noise(i,j,1)
            if tex=='stone':f=.72+.5*noise(np.floor((i+np.floor(j/5)*2)/5),np.floor(j/4),2)+.1*noise(i,j,3)
            if tex=='brick':f=np.where((np.mod(j,5)==0)|(np.mod(i+np.floor(j/5)*5,10)==0),.68,.92+.22*noise(np.floor((i+np.floor(j/5)*5)/10),np.floor(j/5),4))
            if tex=='plank':f=np.where(np.mod(j,5)==0,.68,.92+.18*noise(np.floor(i/3),np.floor(j/5),5))
            if tex=='bark':f=.72+.45*noise(i,np.floor(j/6),6)
            if tex=='tile':f=np.where(np.mod(j,4)==0,.65,.85+.35*noise(np.floor((i+np.floor(j/4)*2)/4),np.floor(j/4),7))
            if tex=='leaf':f=.55+.85*noise(np.floor(i/2),np.floor(j/2),8)
            if tex=='glass':f=np.where(np.mod(i+j,13)<2,1.35,1.0)
            sh=1.15 if tex=='glow' else shade
            pix=np.clip(np.array(col)*(f*sh)[...,None],0,255)
            img[v0:v1,u0:u1][ok]=pix[ok];sub[ok]=d[ok]
    return Image.fromarray(img.astype(np.uint8))
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',34)
for k,(name,title) in enumerate((('house','Жилой дом'),('forge','Кузница'),('tavern','Таверна'),('bakery','Пекарня'),('barn','Амбар'),('sawmill','Лесопилка'),('mine','Шахта'),('quarry','Каменоломня'),('pier','Рыбацкий причал'),('stable','Хлев'),('hunter','Сторожка охотника'),('carpenter','Плотницкая'),('tanner','Кожевня'),('weaver','Ткацкая'),('builders','Артель строителей'),('healer','Лекарня'),('alchemist','Башня алхимика'),('merchant','Лавка торговца'),('townhall','Ратуша'),('watchtower','Сторожевая вышка'),('barracks','Казармы'),('castle','Замок'),('well','Колодец'),('market','Рынок'),('chapel','Часовня'),('wall','Стена с воротами'))):
    B=scene(k);bad=grounded(B);print(name,'boxes',len(B),'floating',len(bad),bad[:8])
    im=render(B);ImageDraw.Draw(im).text((24,18),title,fill=(20,30,45),font=font);im.save(f'/mnt/user-data/outputs/{name}_v2.png')

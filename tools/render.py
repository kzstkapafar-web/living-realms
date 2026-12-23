"""Эскиз всех чертежей: снаружи и в разрезе. Это рисунок, не скриншот игры."""
exec(open('tools/preview.py').read())
import glob,re
M.update(red=((180,44,44),'noise'),sheet=((232,232,232),'noise'),books=((150,110,70),'brick'))
def boxes(H,sel):
    out=[]
    def b(x,y,z,a,c,d,e,f,g,m):out.append((x+a,y+c,z+d,x+e,y+f,z+g,m))
    for (x,y,z),s in H.items():
        if not sel(x,y,z):continue
        n=s.split(':')[1].split('[')[0]
        m=next((v for k,v in(('deepslate','slate'),('dark_oak','dark'),('spruce','spruce'),('bamboo','thatch'),('stripped_oak','oak'),('brick_stairs','clay'),('brick_slab','clay'),('mossy','mossy'),('stone_brick','sbrick')) if k in n),'oak')
        if n=='stone_stairs':m='stone'
        if n.endswith('_stairs'):
            b(x,y,z,0,0,0,1,.5,1,m);d=re.search('facing=(\\w+)',s).group(1)
            b(x,y,z,*{'east':(.5,.5,0,1,1,1),'west':(0,.5,0,.5,1,1),'north':(0,.5,0,1,1,.5),'south':(0,.5,.5,1,1,1)}[d],m)
        elif n.endswith('slab'):b(x,y,z,0,.5 if 'top' in s else 0,0,1,1 if 'top' in s else .5,1,m)
        elif n.endswith('trapdoor'):b(x,y,z,0,0,0,1,1,.19,m)
        elif n.endswith('door'):b(x,y,z,0,0,.8,1,1,1,'spruce')
        elif 'pane' in n:b(x,y,z,0,0,.44,1,1,.56,'glass') if 'east=true' in s else b(x,y,z,.44,0,0,.56,1,1,'glass')
        elif 'fence' in n or n=='chain':
            b(x,y,z,.4,0,.4,.6,1,.6,'iron' if n=='chain' else m)
        elif n=='chair':b(x,y,z,.15,0,.15,.85,.55,.85,'oak');b(x,y,z,.15,.55,.15,.3,1,.85,'oak')
        elif n.endswith('_bed'):b(x,y,z,0,0,0,1,.55,1,'sheet' if 'head' in s else 'red')
        elif n.endswith('carpet'):b(x,y,z,0,0,0,1,.07,1,'red' if 'red' in n else 'calcite')
        elif n in('oak_pressure_plate','rail'):b(x,y,z,.06,0,.06,.94,.08,.94,'oak' if 'oak' in n else 'iron')
        elif n=='lantern':b(x,y,z,.33,.1,.33,.67,.55,.67,'lamp')
        elif n in('wheat','poppy','dandelion','cornflower','azure_bluet','potted_poppy','candle'):b(x,y,z,.3,0,.3,.7,.6,.7,'thatch' if n=='wheat' else 'red')
        elif n=='ladder':b(x,y,z,.2,0,0,.8,1,.12,'oak')
        elif n=='red_wall_banner':b(x,y,z,.1,-1,0,.9,.8,.1,'red')
        else:
            full=next((v for k,v in(('iron_ore','ore'),('coal_ore','coal'),('gold_ore','gold'),('melon','green'),('pumpkin','yellow'),('gravel','stone'),('diorite','calcite'),('mossy','mossy'),('cobblestone','cobble'),('calcite','calcite'),('stone_brick','sbrick'),('andesite','andesite'),('tuff','stone'),('stone','stone'),('bricks','brick'),('water','water'),('hay','hay'),('bookshelf','books'),('log','log'),('spruce','spruce'),('dark_oak','dark'),('leaves','leaves'),('grass','grass'),('farmland','dirt'),('dirt','dirt'),('red_wool','red'),('blue','blue'),('yellow','yellow'),('green','green'),('purple','purple'),('wool','wool'),('cauldron','iron'),('anvil','iron'),('furnace','cobble'),('smoker','cobble'),('coal','coal'),('raw_iron','ore'),('raw_gold','gold'),('barrel','spruce'),('chest','oak'),('loom','oak'),('table','dark')) if k in n),'oak')
            b(x,y,z,0,0,0,1,1,1,full)
    return out
NAMES=['house','forge','tavern','bakery','barn','sawmill','mine','quarry','pier','stable','hunter','carpenter','tanner','weaver','builders','healer','alchemist','merchant','townhall','watchtower','barracks','castle','well','market','chapel','wall']
for cutaway,out in((False,'outside'),(True,'inside')):
    sheet=Image.new('RGB',(600*6,500*5),(198,222,240))
    for i,n in enumerate(NAMES):
        H={}
        for line in open(f'src/main/resources/data/livingrealms/blueprints/{n}.txt'):
            x,y,z,s=line.split();H[int(x),int(y),int(z)]=s
        sel=(lambda x,y,z:y<=2) if cutaway else (lambda x,y,z:True)
        bx=boxes(H,sel);xs=[c[0] for c in bx];zs=[c[2] for c in bx]
        bx.append((min(xs)-1,-.6,min(zs)-1,max(xs)+2,0,max(zs)+2,'grass'))
        im=render(bx,600,500);ImageDraw.Draw(im).text((8,6),n,fill=(0,0,0));sheet.paste(im,(i%6*600,i//6*500))
    sheet.save(f'/mnt/user-data/outputs/all_{out}.png');sheet.resize((2400,2400*sheet.height//sheet.width)).save(f'/tmp/{out}.png')

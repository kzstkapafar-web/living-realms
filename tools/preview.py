import numpy as np
from PIL import Image,ImageDraw,ImageFont
M={'vroof':((92,58,128),'tile'),'vroof2':((112,74,150),'tile'),'potion':((110,240,160),'glow'),'purple':((140,80,170),'noise'),'green':((80,150,80),'noise'),'dye':((150,95,55),'noise'),'hide':((170,120,82),'noise'),'fish':((140,170,180),'noise'),'pink':((222,160,150),'noise'),'wool':((232,228,218),'noise'),'stone':((126,126,128),'stone'),'stone2':((100,102,106),'stone'),'ore':((150,120,96),'stone'),'gold':((236,190,62),'stone'),'ring':((180,142,92),'plank'),'clay':((150,72,54),'tile'),'clay2':((170,90,62),'tile'),'thatch':((172,138,66),'tile'),'thatch2':((192,160,80),'tile'),'hay':((214,176,52),'plank'),'wheat':((204,180,84),'leaf'),'bread':((190,128,60),'noise'),'sack':((184,162,120),'noise'),'cobble':((122,122,122),'stone'),'mossy':((104,120,84),'stone'),'andesite':((142,144,140),'noise'),'sbrick':((128,129,132),'brick'),'cracked':((108,108,112),'brick'),
'log':((78,54,32),'bark'),'spruce':((112,82,50),'plank'),'oak':((168,134,82),'plank'),'dark':((62,42,26),'plank'),'slate':((68,70,82),'tile'),'slate2':((84,82,92),'tile'),
'calcite':((226,221,206),'noise'),'terra':((206,186,160),'noise'),'brick':((150,82,66),'brick'),'glass':((150,200,220),'glass'),'leaves':((70,120,48),'leaf'),'azalea':((96,140,60),'leaf'),
'red':((200,56,62),'noise'),'yellow':((228,190,60),'noise'),'blue':((90,110,200),'noise'),'grass':((96,142,62),'noise'),'gravel':((140,128,116),'stone'),'dirt':((118,88,60),'noise'),
'iron':((66,68,76),'noise'),'lamp':((255,196,90),'glow'),'lava':((240,110,25),'glow'),'water':((60,116,200),'noise'),'coal':((34,34,38),'stone'),'smoke':((200,200,204),'noise')}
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

import glob,os,io,json
from fontTools.ttLib import TTFont
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
B='/home/claude/rain/'
def ft(n,w=400):
    o=f'{B}fonts/{n}{w}.ttf'
    if not os.path.exists(o): t=TTFont(f'{B}fonts/node_modules/@fontsource/{n}/files/{n}-latin-{w}-normal.woff2'); t.flavor=None; t.save(o)
    return o
AM=(255,150,60);RD=(255,60,46);GN=(70,255,170);CY=(90,220,255);WH=(255,235,205);VI=(180,140,255);PK=(255,110,150)
# id,text,font,colour,bg,style,aspect
S=[('lamp','THE LAST LAMP','limelight',AM,(20,14,12),'neon',5.2),('rainco','DRYWELL COATS','josefin-sans',WH,(24,40,44),'board',5.0),('noodle','NINE BOWLS','bebas-neue',RD,(18,10,10),'neon',3.8),('tea','Marrow & Fenn  TEA','cinzel-decorative',WH,(44,20,18),'board',6.0),('glassw','STORMGLASS BOUGHT','bebas-neue',CY,(10,18,24),'neon',5.6),('hotel','HOTEL|MERIDIAN','limelight',PK,(18,10,16),'neon',2.0),('clock','OSK CLOCKWORKS','poiret-one',AM,(16,20,18),'neon',5.6),('gill','GILL & DAUGHTERS|FISH','josefin-sans',WH,(18,46,52),'board',3.0),('bath','BATHS','monoton',CY,(8,16,20),'neon',2.8),('radio','VALVE RADIO','monoton',GN,(8,18,14),'neon',4.4),('pawn','PAWN','bebas-neue',AM,(30,16,8),'neon',2.0),('hal','HALCYON|WE HOLD THE STORM','josefin-sans',WH,(12,52,60),'board',2.4),('hal2','HALCYON WORKS','cinzel-decorative',CY,(10,24,30),'neon',6.5),('exch','CALDER EXCHANGE','limelight',WH,(20,24,26),'board',7.0),('rail','EVERY LAMP|IS A LITTLE LIGHTNING','josefin-sans',WH,(120,40,26),'poster',.72),('p2','STAY DRY|STAY LAWFUL','bebas-neue',WH,(20,60,66),'poster',.72),('p3','LOST: ONE SKY','limelight',(40,30,24),(214,198,160),'poster',.72),('p4','WATERWORKS|NO ENTRY','bebas-neue',(20,20,20),(214,160,40),'poster',1.5),('vbar','B|A|R','limelight',RD,(16,8,8),'neon',.34),('vrm','R|O|O|M|S','bebas-neue',PK,(14,8,12),'neon',.24),('vtea','T|E|A','cinzel-decorative',GN,(8,16,12),'neon',.34),('vdr','D|R|U|G','tilt-neon',GN,(8,16,12),'neon',.28),('vpic','P|I|C|T|U|R|E|S','limelight',AM,(20,12,8),'neon',.15),('quay','COLDWATER QUAY','josefin-sans',WH,(26,34,38),'board',6.0),('works','CALDER WATERWORKS','cinzel-decorative',WH,(30,28,26),'board',7.6),('num','INSTRUMENTS','fascinate-inline',VI,(12,10,20),'neon',4.6),('open','OPEN','tilt-neon',RD,(10,8,8),'neon',2.2),('coin','LUCKY ANVIL','fascinate-inline',AM,(20,10,8),'neon',4.4)]
def one(s):
    id,tx,fn,col,bg,st,asp=s; L=tx.split('|'); W,H=(int(min(830,186*asp)),0) if asp>=1 else (0,390 if asp>.5 else 560)
    if asp>=1: H=int(W/asp)
    else: W=int(H*asp)
    rng=np.random.default_rng(len(tx)); base=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(base)
    n=rng.random((H//6+1,W//6+1)); im=np.asarray(base).astype(float)*(0.88+.24*np.asarray(Image.fromarray((n*255).astype(np.uint8)).resize((W,H),3))[...,None]/255)
    base=Image.fromarray(im.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(base)
    txt=Image.new('L',(W,H),0); dt=ImageDraw.Draw(txt); area=(W*.88,H*(.72 if st!='poster' else .38)); y0=(H-area[1])/2 if st!='poster' else H*.55
    if asp<.5: area=(W*.72,H*.92); y0=H*.04
    rh=area[1]/len(L)
    for i,l in enumerate(L):
        z=int(rh*1.15)
        while z>8:
            f=ImageFont.truetype(ft(fn),z); b=f.getbbox(l)
            if b[2]-b[0]<=area[0] and b[3]-b[1]<=rh*.8: break
            z-=1
        dt.text(((W-(b[2]-b[0]))/2-b[0],y0+rh*i+(rh-(b[3]-b[1]))/2-b[1]),l,255,font=f)
    if st=='neon':
        if asp>.5: dt.rounded_rectangle((8,8,W-9,H-9),14,outline=255,width=4)
        a=np.asarray(txt).astype(float)/255; g=sum(np.asarray(txt.filter(ImageFilter.GaussianBlur(r))).astype(float)/255*k for r,k in((4,.7),(12,.55),(30,.5))); e=np.asarray(txt.filter(ImageFilter.MinFilter(3))).astype(float)/255
        o=np.asarray(base).astype(float)+g[...,None]*np.array(col)*.62; c=np.array(col)*.75+255*.25; o=o*(1-a[...,None])+a[...,None]*(np.array(col)*(1-e[...,None]*.5)+255*e[...,None]*.5)
    else:
        a=np.asarray(txt).astype(float)/255; w=np.asarray(Image.fromarray((rng.random((H//3+1,W//3+1))*255).astype(np.uint8)).resize((W,H),3))/255.; o=np.asarray(base).astype(float); 
        if st=='poster' and asp<1:
            yy,xx=np.mgrid[0:H,0:W]; cx,cy=W/2,H*.31; rr=np.hypot(xx-cx,yy-cy); an=np.arctan2(yy-cy,xx-cx); ray=(np.sin(an*16)>0)&(rr>W*.2)&(yy<H*.55); o=np.where(ray[...,None],o*1.35,o); cr=rr<W*.18; o=np.where(cr[...,None],np.array(col)*.9,o); bolt=(abs(xx-cx-((yy-cy)%(W*.1)-W*.05)*.8)<W*.022)&cr; o=np.where(bolt[...,None],np.array(bg)*1.,o)
        a=a*(w>.12); o=o*(1-a[...,None])+a[...,None]*np.array(col)*(.8+.2*w[...,None])
        b=Image.fromarray(o.clip(0,255).astype(np.uint8)); ImageDraw.Draw(b).rectangle((6,6,W-7,H-7),outline=tuple(int(c*.8) for c in col),width=3); o=np.asarray(b).astype(float)
    return Image.fromarray(o.clip(0,255).astype(np.uint8)),[c/255 for c in col] if st=='neon' else [.0,.0,.0]
AT=2048; A=Image.new('RGB',(AT,AT)); x=y=h=4; M={}
it=[(s,*one(s)) for s in S]; it.sort(key=lambda t:-t[1].size[1]); x=y=4; h=0
for s,i,c in it:
    if x+i.size[0]+4>AT: x=4; y+=h+8; h=0
    A.paste(i,(x,y)); M[s[0]]=[(x+1)/AT,(y+1)/AT,(x+i.size[0]-1)/AT,(y+i.size[1]-1)/AT,i.size[0]/i.size[1],c]; x+=i.size[0]+8; h=max(h,i.size[1])
print('used',y+h); json.dump(M,open(B+'w/signs.json','w')); os.makedirs(B+'web/public/t',exist_ok=True); A.save(B+'web/public/t/signs.jpg',quality=90); A.resize((1024,1024)).save('/tmp/s.jpg')

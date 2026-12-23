from PIL import Image,ImageDraw,ImageFont
import numpy as np, cv2
D='/home/claude/dwtown/'
S=[('SALOON','THE GILDED SPUR','rye',(58,26,18),(222,186,112)),('GENERAL STORE','DRY GOODS & PROVISIONS','ultra',(214,202,174),(52,38,30)),
('BANK','DUSTWATER SAVINGS & TRUST','ultra',(36,46,40),(214,178,98)),('SHERIFF','DUSTWATER COUNTY','rye',(196,184,156),(46,32,26)),
('HOTEL','ROOMS BY THE NIGHT','ewert',(72,84,74),(232,216,180)),('GUNSMITH','ARMS & AMMUNITION','rye',(44,34,28),(212,172,104)),
('BARBER','HOT BATHS 25c','sancreek',(206,196,172),(112,38,30)),('LIVERY STABLE','HORSES BOARDED','ultra',(98,46,34),(224,210,180)),
('UNDERTAKER','COFFINS MADE TO ORDER','rye',(30,28,26),(200,190,170)),('ASSAY OFFICE','GOLD & SILVER WEIGHED','ultra',(170,136,82),(44,30,22)),
('TELEGRAPH','POST OFFICE','sancreek',(62,74,82),(226,212,178)),('DOCTOR','SURGERY & TONICS','rye',(204,196,176),(36,48,52))]
W,H=1024,256; wood=cv2.cvtColor(cv2.imread(D+'tex/woodgrey_d.jpg'),cv2.COLOR_BGR2RGB)
sheet=Image.new('RGB',(2048,H*6)); rng=np.random.default_rng(1)
fl=cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),1.5); f2=cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),sigmaX=26,sigmaY=5)
for x in (fl,f2): x-=x.mean(); x/=x.std()
def fit(d,t,fn,mw,mh):
    s=mh
    while s>8:
        f=ImageFont.truetype(D+fn+'.ttf',s); b=d.textbbox((0,0),t,font=f)
        if b[2]-b[0]<=mw: return f,b
        s-=3
for i,(a,b,fn,bg,fg) in enumerate(S):
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    d.rectangle((14,14,W-15,H-15),outline=fg,width=5); d.rectangle((26,26,W-27,H-27),outline=fg,width=2)
    f,bb=fit(d,a,fn,W-110,140); x=(W-bb[2]+bb[0])//2-bb[0]; y=100-(bb[3]+bb[1])//2
    d.text((x+5,y+5),a,font=f,fill=tuple(int(c*.45) for c in bg)); d.text((x,y),a,font=f,fill=fg)
    f,bb=fit(d,b,'ultra' if fn!='ultra' else 'rye',W-200,38); d.text(((W-bb[2])//2,205-(bb[3]+bb[1])//2),b,font=f,fill=fg)
    p=np.asarray(im).astype(np.float32); w=np.rot90(wood)[(i*83)%700:(i*83)%700+H].astype(np.float32); l=w.mean(2,keepdims=True)/w.mean()
    m=np.clip((np.roll(f2,(i*37,i*211),(0,1))+.5*fl+1.75)/.35,0,1)[...,None]; q=w*(1-m)+p*(.62+.38*l)*m
    sheet.paste(Image.fromarray(np.clip(q,0,255).astype(np.uint8)),((i%2)*W,(i//2)*H))
sheet.save(D+'tex/signs_d.jpg',quality=93)

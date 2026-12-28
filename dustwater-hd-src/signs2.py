from PIL import Image,ImageDraw,ImageFont
import numpy as np, cv2
D='/home/claude/dwtown/'
def fit(d,t,fn,mw,mh):
    s=mh
    while s>8:
        f=ImageFont.truetype(D+fn+'.ttf',s); b=d.textbbox((0,0),t,font=f)
        if b[2]-b[0]<=mw: return f,b
        s-=2
K=['SALOON','GENERAL STORE','BANK','SHERIFF','HOTEL','GUNSMITH','BARBER','BLACKSMITH','UNDERTAKER','ASSAY OFFICE','TELEGRAPH','DOCTOR','EATING HOUSE','DRESSMAKER','LAUNDRY','ROOMING HOUSE']
TW={'pr':[('GRAND JUNCTION','SALOON & GAMING ROOM'),('HOLLIS & SONS','DRY GOODS  GROCERIES'),('PROSPER BANK','CAPITAL $50,000'),('MARSHAL','CITY OF PROSPER'),('RAILROAD HOTEL','FIFTY ROOMS  GAS LIT'),('KESSLER ARMS','RIFLES  SHOT  POWDER'),('TONSORIAL PARLOR','SHAVE & HOT BATH'),('VULCAN FORGE','WHEELS & IRONWORK'),('MOSS & DAUGHTER','FUNERALS'),('LAND OFFICE','DEEDS & SURVEYS'),('WESTERN WIRE','TELEGRAPH & POST'),('DR. A. PRUITT','PHYSICIAN'),('DELMAR CAFE','BEEFSTEAK 25c'),('MISS ADELAIDE','GOWNS & HATS'),('STEAM LAUNDRY','SHIRTS 5c'),('MRS. ODELL','ROOMS & BOARD')],
 'sr':[('THE LAST ORE','WHISKEY  BEER  FARO'),('MINERS SUPPLY','PICKS  LAMPS  BEANS'),('SILVER RIDGE BANK','ORE BOUGHT'),('JAIL','SILVER RIDGE'),('THE STOPE','BEDS  CLEAN SHEETS'),('POWDER & SHOT','BLASTING CAPS'),('HOT WATER','BATHS 50c  SHAVE 10c'),('TOOLS SHARPENED','DRILL STEEL'),('COFFIN SHOP','PINE OR OAK'),('ASSAYER','SILVER  LEAD  GOLD'),('POST & WIRE','SILVER RIDGE'),('BONESETTER','TEETH PULLED'),('COOK SHACK','ALL DAY'),('MENDING','COATS & BOOTS'),('WASH HOUSE','BLANKETS'),('MRS. TREGEAR','MINERS LODGED')],
 'st':[('CANTINA','LA PALOMA'),('TIENDA','LA ESPERANZA'),('BANCO','SAN TOMAS'),('ALCALDE','SAN TOMAS'),('POSADA','DEL CAMINO'),('ARMERO','ESCOPETAS'),('BARBERO','BANOS'),('HERRERO','HIERRO'),('CARPINTERO','MUEBLES'),('PLATERO','PLATA'),('CORREO','SAN TOMAS'),('CURANDERA','HIERBAS'),('COCINA','DE LUPITA'),('COSTURERA','REBOZOS'),('LAVANDERIA','SAN TOMAS'),('CASA','DE HUESPEDES')],
 'dw':[('THE LAME MULE','BEER 5c'),('PEABODY & CO.','HARDWARE  FEED'),('LOAN OFFICE','DUSTWATER'),('DEPUTY','DUSTWATER COUNTY'),('ALAMO HOUSE','BEDS & BREAKFAST'),('CARTRIDGES','REPAIRS DONE'),('SHAVES','BATH IN BACK'),('SMITHY','SHOES & TIRES'),('CABINET MAKER','ALSO COFFINS'),('SURVEYOR','MAPS & CLAIMS'),('FREIGHT OFFICE','M. QUINN'),('DENTIST','PAINLESS'),('ANNIE’S KITCHEN','PIE TODAY'),('NEEDLE & THREAD','DRESSES'),('WASHING','DONE HERE'),('WIDOW HARKER','BOARDERS TAKEN')],
 'cp':[('CANTEEN','ENLISTED MEN'),('SUTLER','FORT HARLAN'),('PAYMASTER','U.S. ARMY'),('GUARD HOUSE','FORT HARLAN'),('BARRACKS','COMPANY D'),('ARMORY','NO SMOKING'),('BATHS','SATURDAY'),('FARRIER','CAVALRY'),('CARPENTER','LUMBER'),('QUARTERMASTER','STORES'),('SIGNALS','U.S. ARMY'),('SURGEON','FORT HARLAN'),('COOK HOUSE','TWO MEALS'),('TAILOR','UNIFORMS'),('LAUNDRY','FORT HARLAN'),('BUNK HOUSE','TIMBER CAMP')]}
P=[((58,26,18),(222,186,112)),((206,194,166),(48,34,28)),((36,46,40),(214,178,98)),((192,180,152),(46,32,26)),((70,82,74),(232,216,180)),((40,32,26),(212,172,104)),((200,188,162),(112,38,30)),((94,42,32),(226,210,178)),((28,26,24),(200,188,166)),((166,132,80),(42,28,20)),((58,70,80),(226,212,178)),((130,60,40),(236,220,186))]
F=['rye','ultra','ewert','sancreek']; wood=cv2.cvtColor(cv2.imread(D+'tex/woodgrey_d.jpg'),cv2.COLOR_BGR2RGB); W,H=1024,256
for z,(t,L) in enumerate(TW.items()):
    rng=np.random.default_rng(z+3); fl=cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),1.5); f2=cv2.GaussianBlur(rng.random((H,W)).astype(np.float32),(0,0),sigmaX=26,sigmaY=5)
    for x in(fl,f2): x-=x.mean(); x/=x.std()
    sh=Image.new('RGB',(2048,H*8))
    for i,(a,b) in enumerate(L):
        bg,fg=P[(i*5+z*7)%12]; fn=F[(i+z*3)%4]; im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im); q=(i+z)%3
        if q<2: d.rectangle((14,14,W-15,H-15),outline=fg,width=5)
        if q==0: d.rectangle((26,26,W-27,H-27),outline=fg,width=2)
        f,bb=fit(d,a,fn,W-110,140); x=(W-bb[2]+bb[0])//2-bb[0]; y=100-(bb[3]+bb[1])//2; d.text((x+5,y+5),a,font=f,fill=tuple(int(c*.45) for c in bg)); d.text((x,y),a,font=f,fill=fg); f,bb=fit(d,b,'ultra' if fn!='ultra' else 'rye',W-200,38); d.text(((W-bb[2])//2,205-(bb[3]+bb[1])//2),b,font=f,fill=fg)
        p=np.asarray(im).astype(np.float32); w=np.rot90(wood)[(i*83)%700:(i*83)%700+H].astype(np.float32); l=w.mean(2,keepdims=True)/w.mean(); m=np.clip((np.roll(f2,(i*37,i*211),(0,1))+.5*fl+1.75)/.35,0,1)[...,None]; sh.paste(Image.fromarray(np.clip(w*(1-m)+p*(.62+.38*l)*m,0,255).astype(np.uint8)),((i%2)*W,(i//2)*H))
    sh.save(D+f'tex/signs_{t}_d.jpg',quality=92)

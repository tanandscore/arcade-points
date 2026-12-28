B_=lambda *k:(lambda a:a*np.array(k))
def to(a,h0,w,smin,c,k=1,soft=.10,vmin=0):
    "cloth of one hue takes a new colour, keeping its own light, folds and dirt"
    b=cv2.GaussianBlur(a,(0,0),1.6); h=hsv(b); d=np.abs((h[...,0]-h0+180)%360-180); m=np.clip((w-d)/10,0,1)*np.clip((h[...,1]-smin)/soft,0,1)*np.clip((h[...,2]-vmin)/.05,0,1); m=cv2.GaussianBlur(m,(0,0),1.4)[...,None]*k; l=(a*[.3,.59,.11]).sum(2,keepdims=True); g=a-l; return a*(1-m)+(l*np.array(c)+g*.12)*m
BLUE=(212,45)
def cow(shirt,vest=(1,1,1),ker=None): # the first cowboy's clothes: blue cloth, brown leather, red kerchief
    def f(a):
        s=hsv(cv2.GaussianBlur(a,(0,0),1.6)); br=(np.clip((60-np.abs(s[...,0]-25))/20,0,1)*np.clip((s[...,1]-.30)/.1,0,1)*np.clip((.62-s[...,2])/.1,0,1))[...,None]; b=to(a,*BLUE,.10,shirt); return b*(1-br)+b*np.array(vest)*br
    return f
def rug(c=(1,1,1)): return lambda a:nogreen(a)*np.array(c)
def dus(shirt,vest=(1,1,1),jeans=(1.0,.95,.85)):
    def f(a):
        a=to(a,150,60,.08,jeans); s=hsv(a); br=(np.clip((30-np.abs(s[...,0]-15))/10,0,1)*np.clip((s[...,1]-.42)/.08,0,1)*np.clip((.42-s[...,2])/.08,0,1))[...,None]; a=a*(1-br)+a*np.array(vest)*br; return pale(a,shirt,.50,.24)
    return f
CAST={}
CAST['daniel']=dict(body='cowboy',head='Male_Adult_06',hat='western',tri=20000,col=cow((1.25,1.10,.82),(.80,.80,.85)),hatc=B_(1.5,1.35,1.1))
CAST['beard']=dict(body='dusty',head='Male_Adult_05',hat='rugged',tri=20000,col=dus((.80,.84,.95),(.55,.62,.75),(.62,.55,.48)),hatc=B_(1,1,1))
CAST['miner']=dict(body='dusty',head='Male_Adult_08',hat='western',tri=15000,col=dus((.62,.55,.44),(.80,.72,.6),(.72,.62,.48)),hatc=B_(.7,.7,.7))
CAST['hand']=dict(body='western',head='Male_Adult_16',hat='western',tri=15000,col=B_(1.15,1.05,.9),hatc=B_(2.0,1.8,1.45))
CAST['farmer']=dict(body='western',head='Male_Adult_14',hat='dusty',tri=15000,col=B_(.95,.98,1.1),hatc=B_(1.2,1.15,1.0))
CAST['out2']=dict(body='cowboy',head='Male_Adult_02',hat='rugged',tri=17000,col=cow((.52,.42,.36),(.62,.62,.66)),hatc=B_(.8,.75,.7))
CAST['out3']=dict(body='outlaw',head='Male_Adult_11',hat='outlaw',tri=17000,col=B_(.82,.86,.95),hatc=B_(.6,.55,.5))
CAST['out4']=dict(body='rugged',head='Male_Adult_07',hat='cowboy',tri=17000,col=rug((1.15,1.0,.82)),hatc=B_(.75,.7,.65))
CAST['joseph']=dict(body='cowboy',head='Male_Adult_07',hat='rugged',tri=20000,col=cow((1.35,1.28,1.12),(.55,.50,.48)),hatc=B_(.55,.52,.5))
CAST['town1']=dict(body='dusty',head='Male_Adult_12',hat='cowboy',tri=14000,col=dus((.95,.88,.72),(.9,1.05,.9),(.55,.50,.46)),hatc=B_(.85,.8,.7))
CAST['town2']=dict(body='western',head='Male_Adult_04',hat='outlaw',tri=14000,col=B_(1.0,.9,.8),hatc=B_(.8,.7,.55))
CAST['quinn']=dict(body='rugged',head='Female_Adult_09',hat='rugged',tri=20000,wide=.90,H=1.74,hs=.97,col=rug((1.0,1.0,1.05)),hatc=B_(1.1,1.0,.9))

def wom(head,skin,shirt,s1,s2,**k): return dict(body='dress',head=head,tri=14000,mcol=dict(lambert1=skin,VRayMtl16=shirt,VRayMtl15=s1,VRayMtl14=s2),**k)
CAST['ruth']=wom('Female_Adult_07',(.80,.60,.49),(.93,.89,.80),(1.5,1.5,1.5),(1.5,1.5,1.5))
CAST['widow']=wom('Female_Adult_02',(.80,.60,.50),(.50,.56,.62),(1.3,1.0,.85),(1.3,1.0,.85))
CAST['mercy']=wom('Female_Adult_11',(.45,.30,.22),(.72,.40,.24),(1.35,1.4,.85),(1.35,1.4,.85))
CAST['clara']=wom('Female_Adult_17',(.82,.62,.52),(.80,.84,.86),(1.1,1.05,1.15),(1.1,1.05,1.15))
CAST['wom1']=wom('Female_Adult_01',(.80,.60,.50),(.88,.72,.66),(1.9,1.25,1.05),(1.9,1.25,1.05))
CAST['wom2']=wom('Female_Adult_10',(.52,.36,.27),(.90,.84,.66),(1.6,1.2,1.4),(1.6,1.2,1.4))

def grey(k,s=.25,c=(1,1,1)):
    def f(a): l=(a*[.3,.59,.11]).sum(2,keepdims=True); return (l*(1-s)*np.array(c)+a*s)*np.array(k)
    return f
def weave(f,k=.16,seed=3):
    def g(a):
        b=f(a); r=np.random.default_rng(seed); h,w=b.shape[:2]; n=cv2.GaussianBlur(r.random((h,w)).astype(np.float32),(0,0),sigmaX=.5,sigmaY=1.6)+cv2.GaussianBlur(r.random((h,w)).astype(np.float32),(0,0),sigmaX=1.6,sigmaY=.5); n=(n-n.mean())/n.std(); m=cv2.GaussianBlur(r.random((h,w)).astype(np.float32),(0,0),18); m=(m-m.mean())/m.std(); return b*(1+k*.6*n+.07*m)[...,None]
    return g
def gent(head,hat,coat,body,hc,**k): return dict(body='coat',head=head,hat=hat,tri=15000,mfun={'material_1':weave(coat),'Material.001':body},hatc=hc,**k)
CAST['crowe']=gent('Business_Male_04','rugged',grey(.85,.10,(1,1,1.04)),grey(.9,.45,(1,.96,.9)),B_(.6,.6,.6))
CAST['banker']=gent('Business_Male_03','outlaw',grey(1.5,.2,(.95,.98,1.06)),grey(.9,.3),B_(.4,.4,.42))
CAST['whitlock']=gent('Male_Adult_13','rugged',grey(2.1,.35,(1.10,.98,.80)),grey(.8,.35,(1,.95,.9)),B_(1.35,1.2,1.0))
CAST['colonel']=gent('Business_Male_07','cowboy',grey(2.7,.2,(1.05,1,.90)),grey(1.0,.4),B_(1.7,1.65,1.5),wide=1.06)
CAST['padre']=gent('Male_Adult_03',None,grey(.62,.05),grey(.7,.1),None)
CAST['judge']=wom('Business_Female_02',(.80,.60,.50),(.24,.24,.27),(.5,.48,.55),(.5,.48,.55))
CAST['town3']=dict(body='western',head='Male_Adult_01',hat=None,tri=13000,col=B_(1.25,1.1,.95))
CAST['town4']=dict(body='dusty',head='Male_Adult_09',hat='dusty',tri=14000,col=dus((.70,.72,.80),(.6,.6,.6),(.55,.52,.50)),hatc=B_(.6,.6,.65))

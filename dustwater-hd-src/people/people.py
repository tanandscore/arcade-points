def two(**k):
    P={}
    for n,(x,y,z) in k.items():
        if x==0: P[n]=(0,y,z)
        else: P[n+'_l']=(x,y,z); P[n+'_r']=(-x,y,z)
    return P
PEOPLE={}
PEOPLE['hero']=dict(src='cowboy',tri=30000,P=two(pelvis=(0,.525,-.02),spine_01=(0,.585,-.02),spine_03=(0,.715,-.025),neck_01=(0,.835,-.02),Head=(0,.872,.0),clavicle=(.03,.805,-.03),upperarm=(.115,.775,-.05),lowerarm=(.265,.768,-.055),hand=(.405,.765,-.05),thigh=(.058,.49,-.01),calf=(.10,.27,-.005),foot=(.145,.065,-.045),ball=(.165,.02,.045)),
  hat=.915,face=dict(mouth=(0,.866,.062),s=1.0),rigid=[(lambda x,y,z:(x<-.128)&(y<.51)&(y>.34)&(np.abs(x)>.120),'thigh_r')])

PEOPLE['boss']=dict(src='outlaw',tri=30000,dx=.0,P=dict(pelvis=(0,.525,-.02),spine_01=(0,.585,-.02),spine_03=(0,.715,-.025),neck_01=(.005,.835,-.02),Head=(.005,.872,.0),
  clavicle_l=(.035,.81,-.03),upperarm_l=(.105,.775,.0),lowerarm_l=(.150,.635,.0),hand_l=(.170,.525,.045),clavicle_r=(-.03,.81,-.03),upperarm_r=(-.085,.775,-.085),lowerarm_r=(-.125,.645,-.115),hand_r=(-.160,.515,-.085),
  thigh_l=(.055,.50,-.0),calf_l=(.095,.27,.03),foot_l=(.12,.065,-.01),ball_l=(.125,.02,.07),thigh_r=(-.055,.50,-.03),calf_r=(-.075,.27,-.06),foot_r=(-.09,.065,-.09),ball_r=(-.145,.02,-.02)),
  hat=.915,face=dict(mouth=(.02,.879,.040),chin=.853,k=.8),cut=lambda x,y,z:(x<-.142)&(y<.505)&(y>.30)|(x<-.168)&(y<.52)&(y>.3))
PEOPLE['farmer']=dict(src='western',tri=26000,P=two(pelvis=(0,.525,-.02),spine_01=(0,.585,-.02),spine_03=(0,.715,-.025),neck_01=(0,.825,-.025),Head=(0,.862,-.005),clavicle=(.03,.795,-.03),upperarm=(.105,.77,-.035),lowerarm=(.265,.765,-.035),hand=(.415,.762,-.03),thigh=(.052,.49,-.01),calf=(.056,.27,-.02),foot=(.045,.06,-.04),ball=(.045,.02,.04)),
  hat=.915,face=dict(mouth=(0,.859,.050),chin=.838),rigid=[(lambda x,y,z:(np.abs(x)>.098)&(y<.60)&(y>.40)&(x>0)&(np.abs(x)>.103),'pelvis'),(lambda x,y,z:(np.abs(x)>.103)&(y<.60)&(y>.40)&(x<0),'pelvis')])
def skirt(top,amt=.42,arm=lambda x,y,z:np.zeros(len(x),bool)):
    "a long skirt: hangs from the hips, sways a little with each leg, never splits into trousers"
    def f(W,X,J,P):
        x,y,z=X.T; k=(y<top)&~arm(x,y,z); t=np.clip((top-y[k])/top,0,1); s=np.clip(x[k]/.10*.5+.5,0,1); a=amt*np.clip(t*1.6,0,1); W[k]=0; W[k,J('pelvis')]=1-a; W[k,J('thigh_l')]=a*s; W[k,J('thigh_r')]=a*(1-s); b=(y>=top)&(y<top+.05)&~arm(x,y,z); u=(y[b]-top)/.05; W[b]*=u[:,None]; W[b,J('pelvis')]+=1-u
    return f
PEOPLE['out1']=dict(src='rugged',tri=30000,P=two(pelvis=(0,.525,-.01),spine_01=(0,.585,-.01),spine_03=(0,.715,-.015),neck_01=(0,.835,-.02),Head=(0,.872,.0),clavicle=(.03,.815,-.03),upperarm=(.105,.785,-.03),lowerarm=(.215,.675,-.025),hand=(.300,.595,-.005),thigh=(.058,.50,-.01),calf=(.080,.27,-.02),foot=(.095,.065,-.045),ball=(.105,.02,.03)),
  hat=.92,face=dict(mouth=(0,.881,.060),chin=.856,k=.9),rigid=[(lambda x,y,z:(x<-.118)&(y<.56)&(y>.355)&(x>-.17),'thigh_r'),(lambda x,y,z:(x>.118)&(y<.56)&(y>.355)&(x<.17),'thigh_l')])
va=lambda x,y,z:((x<-.150)&(y>.36)&(y<.505)&(np.abs(z)<.07)&(x>-.19)&(y<.50)&(z>-.045))|((z>.115)&(y>.58)&(x>.09))
PEOPLE['lady']=dict(src='victorian',tri=30000,H=1.68,P=dict(pelvis=(0,.545,-.0),spine_01=(0,.60,.0),spine_03=(0,.70,-.0),neck_01=(0,.80,-.005),Head=(0,.832,.01),
  clavicle_l=(.03,.775,-.01),upperarm_l=(.09,.745,-.01),lowerarm_l=(.135,.62,.03),hand_l=(.128,.617,.135),clavicle_r=(-.03,.775,-.01),upperarm_r=(-.09,.745,-.01),lowerarm_r=(-.140,.62,-.0),hand_r=(-.158,.475,.01),
  thigh_l=(.055,.50,.0),thigh_r=(-.055,.50,.0),calf_l=(.06,.27,.0),calf_r=(-.06,.27,.0),foot_l=(.06,.06,-.02),foot_r=(-.06,.06,-.02),ball_l=(.07,.02,.05),ball_r=(-.07,.02,.05)),
  hat=.90,face=dict(mouth=(0,.837,.060),chin=.815,s=.95),fix=skirt(.50,.42,va))
import cv2
def hsv(a): return cv2.cvtColor(a.astype(np.float32),cv2.COLOR_RGB2HSV)   # hue 0..360
def rgb(h): return cv2.cvtColor(h.astype(np.float32),cv2.COLOR_HSV2RGB)
def nogreen(a):
    "a beard is never green"
    h=hsv(a); k=np.clip(1-np.abs(h[...,0]-105)/60,0,1)*np.clip(h[...,1]*4,0,1); h[...,1]*=1-.9*k; h[...,0]=np.where(k>.05,28,h[...,0]); return rgb(h)
PEOPLE['out1'].update(tri=22000,col=nogreen)
def pale(a,c,lo=.45,sat=.30): # pale cloth takes a dye
    h=hsv(a); k=np.clip((h[...,2]-lo)/.12,0,1)*np.clip((sat-h[...,1])/.06,0,1); k=cv2.GaussianBlur(k,(0,0),1.2)[...,None]; return a*(1-k)+a*np.array(c)*k
def shift(a,h0,w,dh,ks=1,kv=1,smin=.12):
    h=hsv(a); d=np.abs((h[...,0]-h0+180)%360-180); k=np.clip((w-d)/8,0,1)*np.clip((h[...,1]-smin)/.05,0,1); h[...,0]=(h[...,0]+dh*k)%360; h[...,1]*=1+(ks-1)*k; h[...,2]*=1+(kv-1)*k; return rgb(h)
_d=dict(src='dusty',tri=22000,dx=.0,P=dict(pelvis=(-.01,.535,-.02),spine_01=(-.015,.595,-.02),spine_03=(-.03,.72,-.03),neck_01=(-.035,.838,-.015),Head=(-.035,.875,.005),
  clavicle_l=(-.005,.815,-.03),upperarm_l=(.065,.785,-.035),lowerarm_l=(.105,.655,-.045),hand_l=(.050,.560,.030),clavicle_r=(-.065,.815,-.03),upperarm_r=(-.135,.785,-.035),lowerarm_r=(-.165,.635,-.045),hand_r=(-.150,.495,-.005),
  thigh_l=(.040,.505,-.01),calf_l=(.085,.28,-.02),foot_l=(.105,.055,-.045),ball_l=(.145,.02,.02),thigh_r=(-.060,.505,-.0),calf_r=(-.075,.28,.01),foot_r=(-.055,.055,-.02),ball_r=(-.055,.02,.05)),
  hat=.925,face=dict(mouth=(-.038,.880,.052),chin=.858,s=.95))
PEOPLE['old']=dict(_d)
PEOPLE['amos']=dict(_d,col=lambda a:pale(shift(a,20,26,0,.55,.62),(.50,.30,.24)))

def pocket(W,X,J,P): # the hand in the pocket lets go of the trousers
    x,y,z=X.T; a,b=P['lowerarm_l'],P['hand_l']; v=b-a; t=np.clip(((X-a)@v)/(v@v),0,1.35); r=np.linalg.norm(X-a-t[:,None]*v,axis=1); k=(x>-.03)&(y<.60)&(r>.026); A=[J(n) for n in JN if re.search('_l$',n) and re.search('arm|hand',n)]; s=W[np.ix_(k,A)].sum(1); W[np.ix_(k,A)]=0; lo=(y<.52); kk=np.where(k)[0]; W[kk,J('pelvis')]+=s
for _n in('old','amos'): PEOPLE[_n]['fix']=pocket
PEOPLE['dress']=dict(src='dress',tri=17000,H=1.66,P=two(pelvis=(0,.535,-.01),spine_01=(0,.60,-.01),spine_03=(0,.715,-.0),neck_01=(0,.828,-.012),Head=(0,.862,.0),clavicle=(.03,.805,-.02),upperarm=(.092,.795,-.025),lowerarm=(.212,.725,-.035),hand=(.340,.660,-.02),thigh=(.052,.50,.0),calf=(.055,.27,.0),foot=(.055,.06,-.02),ball=(.06,.02,.05)),
  face=dict(mouth=(0,.88,.05)),fix=skirt(.56,.50),mcut=dict(lambert1=lambda x,y,z:(np.abs(x)<.330)))

def longcoat(W,X,J,P,M): # the coat hangs from the hips and swings with the legs, the legs move inside it
    x,y,z=X.T; k=(M=='material_1')&(y<.56); t=np.clip((.56-y[k])/.34,0,1); s=np.clip(x[k]/.07*.5+.5,0,1); a=.62*np.clip(t*1.5,0,1); W[k]=0; W[k,J('pelvis')]=1-a; W[k,J('thigh_l')]=a*s; W[k,J('thigh_r')]=a*(1-s)
PEOPLE['coat']=dict(src='hunter',skip=r"material_7|Glass|[.]00[25]$| [.]001$|material$",tri=17000,P=two(pelvis=(0,.53,.0),spine_01=(0,.59,.0),spine_03=(0,.715,-.01),neck_01=(0,.835,-.01),Head=(0,.868,.005),clavicle=(.03,.81,-.02),upperarm=(.108,.79,-.02),lowerarm=(.235,.695,-.015),hand=(.345,.600,.005),thigh=(.050,.50,.0),calf=(.085,.27,-.005),foot=(.115,.07,-.02),ball=(.125,.02,.05)),
  face=dict(mouth=(0,.875,.06)),fixm=longcoat)

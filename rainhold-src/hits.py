from mxr import *
from scipy.signal import find_peaks
g=lambda X,s:(X['index_01'+s]+X['pinky_01'+s])/2
def tips(p,k,L=1.1):
    r=ret(p,k); X=fk(r['G'],r['pel']); f=X['index_01_r']-X['pinky_01_r']; f/=np.linalg.norm(f,axis=1,keepdims=True); a={}
    a['tip']=g(X,'_r')+f*L; a['hr']=X['hand_r'];a['hl']=X['hand_l'];a['fr']=X['foot_r'];a['fl']=X['foot_l']; o=[]
    sp={q:np.linalg.norm(np.gradient(gaussian_filter1d(v,.6,axis=0)-r['pel']*[1,0,1],1/30,axis=0),axis=1) for q,v in a.items()}
    return r,X,sp
def show(p,k,ch,th):
    r,X,sp=tips(p,k); s=''
    for c in ch: pk_,_=find_peaks(sp[c],height=th[c],distance=5); s+=f' {c}:'+' '.join(f'{i/30:.2f}({sp[c][i]:.0f})' for i in pk_)
    z=r['pel']; print(f'{k[:34]:34s} T{len(z)/30:.2f} dz{z[-1,2]-z[0,2]:.1f}{s}')
if __name__=='__main__':
    T=dict(tip=9,hr=4.5,hl=4.5,fr=5,fl=5)
    for k in ['great sword slash','great sword slash (2)','great sword slash (3)','great sword slash (4)','great sword slash (5)','great sword attack','great sword high spin attack','great sword jump attack','great sword slide attack','great sword kick']: show('gs',k,['tip'],T)
    for k in pk('ss'): 
        if 'slash' in k or 'attack' in k: show('ss',k,['tip'],T)
    for k in pk('ax'):
        if 'attack' in k: show('ax',k,['tip','hr'],T)
    for q in('sg','cr'):
        for k in pk(q): show(q,k,['hr','hl','fr','fl'],T)
    for k in pk('pm'):
        if 'Magic' in k or 'ast' in k: show('pm',k,['hr','hl'],T)

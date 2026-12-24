from chr import *
who=sys.argv[1:]
if 'bram' in who:
    g,ms,P=fromglb('src/balth.glb',('Std_Tongue','Std_Cornea_R','Std_Cornea_L','Std_Eyelash','Mouth','LaceEnds'))
    big={'DS_Denim_Jacket':2048,'Std_Skin_Head':2048,'Std_Skin_Arm':2048,'OSteel_M_Arms_L':2048,'EL_M_Pants_L':1024,'Std_Skin_Body':1024}
    M={m['mat']:tex(g,m['gm'],big.get(m['mat'],512)) for m in ms}
    for k,o in M.items():
        o['f']=o['f'][:3]+[1]
        if k.startswith('Std_Skin'): o['r']=.52; o['x']=dict(skin=1)
        if k=='OSteel_M_Arms_L': o['r']=.55; o['m']=.2
        if k in('SockHeel','SockToe','SockBody','SockTrim'): o['f']=[.05,.05,.05,1]
        if k in('SideWalls','Laces','InnerPadding','LaceBrace','Shoe','Tongue','Sole'): o['f']=[.10,.075,.06,1]
        if k=='legcuffs': o['f']=[.4,.35,.3,1]
        if k=='DS_Denim_Jacket': o['f']=[.55,.42,.34,1]; o['ds']=True
        if k=='EL_M_Pants_L': o['f']=[.8,.75,.7,1]
        if 'Eye_' in k: o['r']=.10; o['x']=dict(eye=1)
        if k=='Teeth': o['x']=dict(teeth=1); o['r']=.3
    for m in ms: m['face']='head' if m['mat']=='Std_Skin_Head' else 'eye' if 'Std_Eye_' in m['mat'] else 'teeth' if m['mat']=='Teeth' else None
    for m in ms:
        if m['mat'] in('Laces','SockBody','InnerPadding','SockHeel','SockToe','LaceBrace'): simp(m,.25)
    build('bram',ms,P,M,1.98)
if 'warden' in who:
    g,ms,P=fromglb('src/officer.glb',('Scifi_gun_4k',)); M={m['mat']:tex(g,m['gm'],2048 if m['mat'] in('torso','helmet','legs') else 1024) for m in ms}
    for k,o in M.items(): o['r']=.38; o['m']=.85; o['f']=[1,1,1,1]
    M['Default']=dict(f=[.05,.35,.42,1],r=.2,m=0,ef=[.35,1,1],x=dict(glow=3.2))
    for m in ms:
        if len(m['I'])>30000: simp(m,.28)
        elif len(m['I'])>12000: simp(m,.7)
    build('warden',ms,P,M,1.86)
if 'stoker' in who:
    g,ms,P=fromglb('src/robot.glb'); M={m['mat']:tex(g,m['gm'],2048,tint='opaque') for m in ms}
    for k,o in M.items(): o['mask']=False
    for m in ms: simp(m,.30 if len(m['I'])>40000 else .7)
    build('stoker',ms,P,M,2.75)

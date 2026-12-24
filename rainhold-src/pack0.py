import city,kitr,numpy as np
tot=0
for m,l in sorted(kitr.P.items(),key=lambda t:-len(t[1])): print(m,len(l),end=' | '); tot+=len(l)
print('\nquads',tot,'lamps',len(kitr.LAMP),'areas',len(kitr.AREA),'cols',len(kitr.COL),'wid',kitr.WID)

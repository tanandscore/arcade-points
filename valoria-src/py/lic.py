import json,struct,sys
for f in sys.argv[1:]:
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); e=j['asset'].get('extras',{}); 
    lo=[1e9]*3;hi=[-1e9]*3; tri=0
    for m in j['meshes']:
        for p in m['primitives']:
            a=j['accessors'][p['attributes']['POSITION']]; lo=[min(x,y) for x,y in zip(lo,a['min'])]; hi=[max(x,y) for x,y in zip(hi,a['max'])]; tri+=j['accessors'][p['indices']]['count']//3 if 'indices' in p else a['count']//3
    print(f.split('/')[-1],'|',e.get('title'),'|',e.get('author'),'|',e.get('license'),'| tris',tri,'size',[round(h-l,2) for h,l in zip(hi,lo)],'mats',len(j.get('materials',[])))

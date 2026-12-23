import sys; sys.argv=['x','saloon','960','24','0','232']
s=open('/home/claude/dwtown/render.py').read()
s=s.replace("cams={","cams={'bar':((8.0,6.4,1.95),(15.5,9.0,1.45),20),").replace("a=sys.argv;","a=['x','bar','960','40','0','232'];")
s=s.replace("nm=a[1];","import town\nfor p,e in town.INT:\n    q=bpy.data.lights.new('l','POINT'); q.energy=e; q.color=(1,.6,.29); q.shadow_soft_size=.12; x=bpy.data.objects.new('l',q); x.location=p; sc.collection.objects.link(x)\nnm=a[1];")
exec(s)

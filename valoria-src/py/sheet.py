from PIL import Image,ImageDraw
import sys
L=sys.argv[1:]; W=Image.new('RGB',(1600,400*((len(L)+3)//4)))
for i,f in enumerate(L):
    im=Image.open(f); im.thumbnail((400,400)); W.paste(im,(400*(i%4),400*(i//4))); ImageDraw.Draw(W).text((400*(i%4)+5,400*(i//4)+5),f.split('/')[-1][:-4],fill=(255,0,0))
W.save('/tmp/m.jpg',quality=88)

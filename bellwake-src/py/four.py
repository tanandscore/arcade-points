import sys; from PIL import Image
n=sys.argv[2:]; W=Image.new('RGB',(1920,540*((len(n)+1)//2)))
for i,f in enumerate(n): W.paste(Image.open(f).convert('RGB').resize((960,540)),((i%2)*960,(i//2)*540))
W.save(sys.argv[1],quality=88)

from PIL import Image
import sys
i=Image.open(sys.argv[1]); b=[int(x) for x in sys.argv[2].split(',')]; c=i.crop(b); c.thumbnail((1500,900)); c.save(sys.argv[3],quality=90); print(i.size)

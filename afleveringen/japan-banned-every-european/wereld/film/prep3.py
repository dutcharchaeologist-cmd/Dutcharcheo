# Laatste uitsneden voor de hele film (na prep.py, prep2.py en kaartj.py): python prep3.py
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
B='/tmp/claude-0/s/482401277063/scratchpad/japan/beeld/'
im=Image.open(B+'NG-1978-111.jpg').convert('RGB');W,H=im.size;im.crop((int(.14*W),int(.592*H),int(.86*W),int(.868*H))).save('tex/siebold.jpg',quality=92)
r=Image.open(B+'NG-1977-4.jpg').convert('RGB').crop((60,18,15990,890));W,H=r.size
for k in range(4):r.crop((k*W//4,0,(k+1)*W//4,H)).save('tex/rol%d.jpg'%k,quality=92)
# boeren: na prep2.py nog eens bijsnijden met (.13,.10,.87,.90); plaat.jpg is de schotel van Dirk Hartog uit de vorige film (Rijksmuseum NG-NM-825)

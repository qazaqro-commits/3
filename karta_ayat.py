from PIL import Image,ImageDraw,ImageFont
import sys,glob
F=glob.glob('fonts/NotoSerifDisplay*')[0]
def f(s,w=400):
    x=ImageFont.truetype(F,s); x.set_variation_by_axes([w,100]) if len(x.get_variation_axes())==2 else None; return x
im=Image.new('RGB',(1080,1920),(0,0,0));d=ImageDraw.Draw(im)
L=['«Ей, иман келтіргендер!','Садақаларыңды міндетсіну','және ренжіту арқылы','жоққа шығармаңдар»']
y=690
for l in L: d.text((540,y),l,font=f(66),fill=(242,238,228),anchor='mm'); y+=100
d.text((540,y+40),'Бақара сүресі, 264-аят',font=f(42),fill=(205,170,105),anchor='mm')
d.line((470,1330,610,1330),fill=(205,170,105),width=2)
d.text((540,1410),'Қадыр фонд',font=f(60,600),fill=(242,238,228),anchor='mm')
im.save(sys.argv[1])

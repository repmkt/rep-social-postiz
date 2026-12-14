from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT='fonts/BarlowCondensed-Bold.ttf'
GR=(68,68,68)
src=Image.open('rt/rep-tools/public/logos/rep-tools-logo.png').convert('RGBA')
symbol=src.crop((0,0,282,226))
def glyphs(text,cap=208):
    f=ImageFont.truetype(FONT,400); b=f.getbbox('H'); s=cap/(b[3]-b[1]); return ImageFont.truetype(FONT,round(400*s))
def word(text,track):
    f=glyphs(text)
    ims=[]
    for ch in text:
        bb=f.getbbox(ch); im=Image.new('L',(bb[2]-bb[0]+40,300),0); d=ImageDraw.Draw(im)
        d.text((20-bb[0],20-bb[1]+0),ch,font=f,fill=255); ims.append((im.crop(im.getbbox()),bb[1]))
    top=min(o for _,o in ims)
    W=sum(i.width for i,_ in ims)+track*(len(ims)-1); H=max(i.height+o-top for i,o in ims)
    out=Image.new('L',(W+20,H+20),0); x=10
    for i,o in ims: out.paste(i,(x,10+o-top)); x+=i.width+track
    # arredondar cantos como no original
    a=out.filter(ImageFilter.GaussianBlur(3.2)).point(lambda v: 0 if v<100 else (255 if v>155 else int((v-100)*255/55)))
    a=a.crop(a.getbbox())
    rgba=Image.new('RGBA',a.size,GR+(255,)); rgba.putalpha(a); return rgba
# calibrar tracking com TOOLS (largura original 694)
for t in range(10,50,2):
    if word('TOOLS',t).width>=694: TR=t; break
print('track',TR, word('TOOLS',TR).size)
def logo(text,color=GR):
    w=word(text,TR)
    if color!=GR:
        c=Image.new('RGBA',w.size,color+(255,)); c.putalpha(w.split()[3]); w=c
    W=334+w.width; im=Image.new('RGBA',(W,226),(0,0,0,0)); im.paste(symbol,(0,0),symbol)
    im.paste(w,(334,226-w.height),w); return im
logo('TOOLS').save('brand/check-tools.png')
l=logo('SOCIAL'); l.save('brand/rep-social-logo.png'); print('social',l.size)
logo('SOCIAL',(255,255,255)).save('brand/rep-social-logo-branca.png')
# comparação
cmp=Image.new('RGB',(1300,226*3+60),'white')
for i,p in enumerate([src,Image.open('brand/check-tools.png'),l]): cmp.paste(p,(20,20+i*(226+10)),p)
cmp.save('brand/cmp.png')
dark=Image.new('RGB',(l.width+80,306),(14,14,14)); w=Image.open('brand/rep-social-logo-branca.png'); dark.paste(w,(40,40),w); dark.save('brand/dark-preview.png')

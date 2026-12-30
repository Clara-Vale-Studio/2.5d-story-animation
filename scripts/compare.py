"""A/B the same English shot, then play the two movement windows at half speed."""
import subprocess as sp, sys
from PIL import Image,ImageDraw,ImageFont
def font(px):
    for f in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf','DejaVuSans-Bold.ttf']:
        try:return ImageFont.truetype(f,px)
        except OSError:pass
    return ImageFont.load_default()
title,sub=font(32),font(24)
old,new,out=sys.argv[1:]
segments=[(0,225,1,'FULL SHOT'),(0,68,2,'WALK   /   FOOT CONTACT'),(82,82,2,'TURN   /   REACH')]
total=sum(n*repeat for _,n,repeat,_ in segments)/25
def source(p,i,n):
    return sp.Popen(['ffmpeg','-v','error','-ss',str(i/25),'-i',p,'-an','-frames:v',str(n),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=sp.PIPE)
enc=sp.Popen(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x720','-r','25','-i','-','-i',new,'-map','0:v','-map','1:a','-af','apad=whole_dur='+str(total),'-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-n',out],stdin=sp.PIPE)
for start,n,reps,caption in segments:
    procs=[source(p,start,n) for p in [old,new]]
    for i in range(n):
        im=Image.new('RGB',(1920,720),'#111a27')
        d=ImageDraw.Draw(im)
        for k,p in enumerate(procs):
            frame=Image.frombytes('RGB',(1280,720),p.stdout.read(1280*720*3))
            if reps>1:
                x=0 if start==0 else 224
                frame=frame.crop((x,92,x+1056,686))
            im.paste(frame.resize((960,540),Image.Resampling.LANCZOS),(960*k,86))
            d.text((34+960*k,25),['A    /    KEYFRAMES','B    /    RIGIFY  +  MOCAP'][k],font=title,fill=['#f4d9a9','#74e2c6'][k])
        d.line((960,86,960,625),'#111a27',4)
        d.text((35,657),caption,font=sub,fill='white')
        d.text((1880,657),f'{(i+start)/25:.2f} s      /      {1/reps:g}x',font=sub,fill='#b1c0d7',anchor='ra')
        d.rectangle((0,713,(i+1)*1920/n,720),fill='#74e2c6')
        enc.stdin.write(im.tobytes()*reps)
    assert all(p.wait()==0 for p in procs)
enc.stdin.close()
assert enc.wait()==0

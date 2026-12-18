"""Add an original stereo score and atlas typography to the Blender frames."""
import math
import sys
import wave
import subprocess
from pathlib import Path
import numpy as np

out=Path(sys.argv[1]).resolve()
font=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else Path('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf')
assert font.is_file(), 'Pass a path to a serif font as the second argument.'
sr=48000
duration=570/18
t=np.arange(round(duration*sr))/sr
rng=np.random.default_rng(40205)
mix=np.zeros((len(t),2))
tau=2*math.pi

def add(start,x,pan=0):
    j=int(start*sr);x=x[:len(t)-j]
    mix[j:j+len(x),0]+=x*math.sqrt((1-pan)*.5)
    mix[j:j+len(x),1]+=x*math.sqrt((1+pan)*.5)
def voice(start,dur,midi,gain,pan=0,mode='pluck'):
    u=np.arange(int(sr*dur))/sr
    f=440*2**((midi-69)/12)
    if mode=='bow':
        env=np.minimum(1,u/.32)*np.minimum(1,(dur-u)/.42)
        w=tau*f*u+.22*np.sin(tau*4.4*u)
        x=(np.sin(w)+.34*np.sin(w*2)+.12*np.sin(w*3))*env
    else:
        env=(1-np.exp(-u*240))*np.exp(-u*3.8)
        x=(np.sin(tau*f*u)+.31*np.sin(tau*f*2.01*u)+.09*np.sin(tau*f*3.41*u))*env
    add(start,x*gain,pan)

for start, notes in [(0,[38,45,50]),(4.9,[34,41,53]),(9.9,[36,43,55]),(14.9,[38,45,57]),(19.4,[41,48,57]),(23.9,[36,43,55]),(28.28,[38,45,62])]:
    for j,n in enumerate(notes):voice(start,3.4 if start>14 else 5.5,n,.10-j*.021,(j-1)*.38,'bow')
for start,notes in [(1.28,[62,65,64,69,67]),(5.62,[58,62,65,69,67]),(10.52,[60,64,67,71,69]),(15.08,[62,69,67,65,64]),(19.52,[65,69,72,74,69]),(24.02,[60,64,67,72,71]),(28.34,[62,69,74,77,81])]:
    for j,n in enumerate(notes):
        a=start+[0,.41,1.06,1.52,2.05][j]
        voice(a,1.35,n,.084,(-1)**j*.22)
        voice(a+.18,.92,n,.024,.42*(-1)**(j+1))
for k,start in enumerate(np.arange(.35,31.2,.51)):
    u=np.arange(int(sr*.13))/sr
    x=(np.sin(tau*(510*u+22*u*u))*.22+rng.normal(size=len(u))*.23)
    add(start,x*np.exp(-u*58)*(.144 if k%4==0 else .074),(-1)**k*.35)
for start in [.0,4.93,9.94,14.94,19.39,23.85,28.28]:
    u=np.arange(int(sr*1.15))/sr
    add(start,(np.sin(tau*(48*u+1.8*(1-np.exp(-u*9))))+.15*np.sin(tau*91*u))*np.exp(-u*5)*np.minimum(1,u/.015)*.23)
fader=np.minimum(1,t/.28)*np.clip((duration-t)/1.08,0,1)
mix*=fader[:,None];mix*=.83/max(.83,np.max(np.abs(mix)))
wav=out/'Vijayawada-score.wav'
with wave.open(str(wav),'wb') as f:
    f.setparams((2,2,sr,0,'NONE','not compressed'));f.writeframes((mix*32767).astype('<i2').tobytes())

def title(label, size, x, y, start, end, color):
    alpha=f"min(1\,(t-{start})/.35)*min(1\,({end}-t)/.38)"
    return (f"drawtext=fontfile='{font}':text='{label}':fontsize={size}:fontcolor={color}"
            f":x={x}:y={y}:shadowcolor=black@0.8:shadowx=2:shadowy=2"
            f":alpha='{alpha}':enable='between(t,{start},{end})'")
titles=[]
for i, (n, label, k, a, b) in enumerate([
    ('I   /   THE KRISHNA RIVER','Bhavani Island','An island rises from the current',.32,4.78),
    ('II  /   THE CROSSING','Prakasam Barrage','The gates of the Krishna',5.16,9.78),
    ('III  /   THE HILL','Kanaka Durga Temple','On Indrakeeladri',10.16,14.78),
    ('IV  /   THE SECOND CROSSING','Kanaka Durga Varadhi','Across the Krishna',15.16,19.27),
    ('V   /   HEALTH SCIENCES','Dr. NTR University','Near Ramavarappadu',19.56,23.72),
    ('VI  /   ENGINEERING','V.R. Siddhartha Engineering College','Kanuru',24.04,28.16)]):
    titles.extend([title(n,13,41,382,a,b,'0xe5af5c'),title(label,39,40,406,a,b,'0xffe7b9'),title(k,16,42,460,a,b,'0xf3dbb9')])
titles.extend([title('A CITY ON THE KRISHNA',16,'(w-tw)/2',381,28.45,31.68,'0xffcc81'),
               title('V I J A Y A W A D A',55,'(w-tw)/2',410,28.54,31.68,'0xffedc7'),
               title('A N D H R A   P R A D E S H',13,'(w-tw)/2',485,28.62,31.68,'0xffcc81')])
vf="scale=960:540:flags=lanczos,eq=contrast=1.05:saturation=0.89,vignette=PI/5.5,"+','.join(titles)+",fade=t=in:st=0:d=0.32,fade=t=out:st=31.26:d=0.40"
subprocess.run(['ffmpeg','-v','error','-y','-framerate','18','-start_number','1','-i',str(out/'frame-%04d.png'),
    '-i',str(wav),'-vf',vf,'-frames:v','570','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',
    '-c:a','aac','-b:a','192k','-movflags','+faststart',str(out/'Vijayawada-Clockwork-Intro.mp4')],check=True)

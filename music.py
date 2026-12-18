"""Lumikide, 64 second loop. Rebuild with Python + NumPy + FFmpeg."""
import subprocess,numpy as np
rate=44100
buf=np.zeros((rate*64,2))
def note(start,key,gain,pan,pad=False):
    i=np.arange(rate*(10 if pad else 6))
    t=i/rate
    ph=t*2*np.pi*440*2**((key-69)/12)
    if pad:
        env=np.sin(np.pi*t/10)**2
        y=(np.sin(ph)+.48*np.sin(ph*1.003)+.31*np.sin(ph*2.002)+.12*np.sin(ph*3.001))*env
    else:
        env=(1-np.exp(-t*95))*np.exp(-1.22*t)
        y=(np.sin(ph)+.42*np.sin(2.003*ph)*np.exp(-t)+.19*np.sin(3.018*ph)*np.exp(-3*t)+.06*np.sin(5.41*ph)*np.exp(-8*t))*env
    buf[(i+int(start*rate))%len(buf)]+=y[:,None]*gain*np.sqrt([1-pan,pan])
chords=[[38,50,57,61,66],[35,47,54,62,66],[31,50,55,59,66],[33,52,57,62,64],
        [35,47,54,61,62],[30,49,54,57,64],[31,50,55,59,62],[33,52,57,61,64]]
mel=[[78,81,76,74],[73,74,78],[71,74,81,83],[81,76,73],[78,76,74,73],[69,73,76],[74,71,69,66],[64,69,73]]
for j,ch in enumerate(chords):
    for k,n in enumerate(ch):
        note(j*8-2.7+.09*k,n,.115,.2+.15*k,True)
        note(j*8+k*.65,n+12,.076,.7-.085*k)
    for k,n in enumerate(mel[j]):
        note(j*8+[.1,1.44,3.98,5.33][k],n,.178,.32+.1*k)
        note(j*8+[.1,1.44,3.98,5.33][k]+.677,n+12,.031,.75-.11*k)
for delay in [.143,.257,.41,.69,1.33]:
    buf+=.19*np.roll(buf[:,::-1],int(delay*rate),axis=0)
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(rate),'-ac','2','-i','-','-c:a','libvorbis','-q:a','5','assets/Noel.ogg'],input=(buf*(.77/np.max(np.abs(buf)))).astype('f4').tobytes(),check=True)

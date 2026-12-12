"""Original synthesized instructional samples, not sampled Casio tones."""
import math,random,wave,array
from pathlib import Path
RATE=16000
def write(path,values,target=.13):
    # Match the RMS of the initial sustained portion, not perceived loudness.
    section=values[:min(len(values),RATE)]
    rms=math.sqrt(sum(v*v for v in section)/max(1,len(section)))
    peak=max(abs(v) for v in values) or 1
    gain=min(target/max(.0001,rms),.86/peak)
    samples=array.array("h",(round(max(-1,min(1,v*gain))*32767) for v in values))
    import sys
    if sys.byteorder!="little":samples.byteswap()
    with wave.open(str(path),"wb") as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE);w.writeframes(samples.tobytes())
def generate(out):
    out.mkdir(parents=True,exist_ok=True)
    for voice in ("piano","organ","strings"):
        for note in (36,48,60,72,84,96):
            hz=440*2**((note-69)/12)
            harmonics=[(i,a) for i,a in ([(1,1),(2,.52),(3,.24),(4,.1)] if voice=="piano" else [(1,1),(2,.17),(3,.58),(5,.29)] if voice=="organ" else [(1,1),(2,.65),(3,.48),(4,.35),(5,.22),(6,.13)]) if hz*i<RATE*.44]
            def sample(t):
                if voice=="piano":env=min(1,t/.008)*(.24+.76*math.exp(-t*1.6))
                elif voice=="organ":env=min(1,t/.025)*.8
                else:env=min(1,t/.16)*(.82+.07*math.sin(2*math.pi*5*t))
                env*=min(1,(10-t)/.025)
                phase=2*math.pi*hz*t+(.24*math.sin(2*math.pi*5*t) if voice=="strings" else 0)
                return env*sum(a*math.sin(i*phase) for i,a in harmonics)
            write(out/(voice+"_"+str(note)+".wav"),[sample(i/RATE) for i in range(10*RATE)])
    rng=random.Random(158)
    for sound in ("click","kick","snare","closed_hihat","shaker"):
        length=.28 if sound=="kick" else .19 if sound=="snare" else .09
        vals=[];last=0
        for i in range(int(RATE*length)):
            t=i/RATE;noise=rng.uniform(-1,1);hp=noise-last;last=noise
            if sound=="kick":v=math.sin(2*math.pi*(49*t+48*(1-math.exp(-t*35))/35))*math.exp(-t*13)
            elif sound=="snare":v=(.72*noise+.28*math.sin(2*math.pi*180*t))*math.exp(-t*26)
            elif sound=="click":v=math.sin(2*math.pi*1300*t)*math.exp(-t*75)
            else:v=hp*math.exp(-t*(65 if sound=="closed_hihat" else 38))
            vals.append(v*min(1,t/.001))
        write(out/(sound+".wav"),vals,.18)

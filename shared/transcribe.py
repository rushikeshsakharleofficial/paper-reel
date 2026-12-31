import os,sys,json
from faster_whisper import WhisperModel
import wave,numpy as np
def load(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; r=w.getframerate()
    return np.interp(np.arange(0,len(a),r/16000),np.arange(len(a)),a).astype(np.float32)
sys.path.insert(0,"shared"); import script
D=getattr(script,"D",{})  # Hinglish films need the multilingual model
ns=[int(a) for a in sys.argv[1:]] or (1,)
m=WhisperModel("medium" if ns[0] in D else "small.en",device="cpu",compute_type="int8",cpu_threads=os.cpu_count())
for n in ns:
    a,w=load(f"shared/audio/v{n}.wav"),[]
    for _ in range(3):  # whisper sometimes stops early: listen again from where it left off
        at=w[-1][2] if w else 0
        if len(a)/16000-at<1.5: break
        s,_i=m.transcribe(a[int(at*16000):],word_timestamps=True,beam_size=5,condition_on_previous_text=False,language="hi" if n in D else "en")
        w+=[[x.word.strip(),round(x.start+at,2),round(x.end+at,2)] for g in s for x in g.words]
    json.dump(w,open(f"shared/audio/v{n}.words.json","w"))
    print(n,len(w),w[-1][2]," ".join(x[0] for x in w))

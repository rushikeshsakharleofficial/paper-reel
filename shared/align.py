"""Time every scripted word from the Whisper word timings -> captions + speaker turns."""
import json,re,difflib,sys
sys.path.insert(0,"shared"); import script; S=script.S; D=getattr(script,"D",{})
norm=lambda w: re.sub(r'[^a-z0-9]','',w.lower().replace('₹','').replace('unauthorised','unauthorized'))
for n,turns in [(n,S[n]) for n in [int(a) for a in sys.argv[1:]] or S]:
    heard=json.load(open(f"shared/audio/v{n}.words.json"))
    words=[(sp,i,w) for i,(sp,t) in enumerate(turns) for w in t.split()]
    if n in D:  # Hindi spelling varies, so match letter by letter against the Devanagari copy
        said=[w for t in D[n] for w in t.split()]; assert len(said)==len(words)
        letters=lambda w: re.sub(r'[^\u0904-\u0939\u0958-\u0961a-z0-9]','',w.lower())  # consonants and full vowels only
        y=[(c,h[1]+(h[2]-h[1])*j/len(letters(h[0])),h[1]+(h[2]-h[1])*(j+1)/len(letters(h[0]))) for h in heard for j,c in enumerate(letters(h[0]))]
        got,best={},{}
        for spelling in (said,[w[2] for w in words]):  # whisper mixes scripts: take each word from the spelling that fits better
            x=[(c,k) for k,w in enumerate(spelling) for c in letters(w)]
            sm=difflib.SequenceMatcher(None,[c[0] for c in x],[c[0] for c in y],autojunk=False)
            found={}
            for i,j,size in sm.get_matching_blocks():
                if size<2: continue
                for k in range(size): found.setdefault(x[i+k][1],[]).append(y[j+k][1:])
            for k,v in found.items():
                score=len(v)/max(1,len(letters(spelling[k])))
                if score>best.get(k,.3): best[k],got[k]=score,v
        keep=[]  # keep the longest run in time order, so one stray match cannot discard everything after it
        for k in sorted(got):
            keep.append(max([c for c in keep if got[c[-1]][0][0]<=got[k][0][0]],key=len,default=[])+[k])
        got={k:got[k] for k in max(keep,key=len,default=[])}
        times=[[got[k][0][0],got[k][-1][1]] if k in got else None for k in range(len(words))]
        for k in range(len(words)):  # words with no match share the gap between their neighbours
            if times[k] is None:
                nxt=next((i for i in range(k+1,len(words)) if times[i]),len(words))
                lo=times[k-1][1] if k else 0; hi=times[nxt][0] if nxt<len(words) else heard[-1][2]
                times[k]=[lo,lo+max(0,hi-lo)/(nxt-k)]
        times=[[round(v,2) for v in t] for t in times]
        print("unmatched words:",[words[k][2] for k in range(len(words)) if k not in got])
    else:
        sm=difflib.SequenceMatcher(None,[norm(w[2]) for w in words],[norm(h[0]) for h in heard],autojunk=False)
        times=[None]*len(words)
        for tag,i1,i2,j1,j2 in sm.get_opcodes():
            if tag=="equal":
                for k in range(i2-i1): times[i1+k]=heard[j1+k][1:]
            elif i2>i1:  # spread the unmatched span evenly
                a=heard[j1][1] if j1<len(heard) else heard[-1][2]; b=heard[j2-1][2] if j2>j1 else a+.3*(i2-i1)
                for k in range(i2-i1): times[i1+k]=[round(a+(b-a)*k/(i2-i1),2),round(a+(b-a)*(k+1)/(i2-i1),2)]
    out=[{"w":w,"s":times[k][0],"e":times[k][1],"who":sp,"turn":i} for k,(sp,i,w) in enumerate(words)]
    tt=[[sp,min(o["s"] for o in out if o["turn"]==i),max(o["e"] for o in out if o["turn"]==i)] for i,(sp,_) in enumerate(turns)]
    json.dump(out,open(f"shared/audio/v{n}.caps.json","w"),ensure_ascii=False)
    json.dump(tt,open(f"shared/audio/v{n}.turns.json","w"))
    print(n,round(len(got)/len(words),2) if n in D else round(sm.ratio(),2),[(t[0][0],t[1],t[2]) for t in tt])

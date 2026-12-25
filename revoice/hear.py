"""hear.py voice16.wav script.txt out.json : word timings, one speech chunk at a time (faster-whisper small, offline)"""
import sys,json,wave,numpy as np
from faster_whisper import WhisperModel
from faster_whisper.vad import get_speech_timestamps,VadOptions
w=wave.open(sys.argv[1]); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
P="Nepali in Roman letters mixed with English. "+" ".join(open(sys.argv[2]).read().split()[:70])
v=[[a["start"]/16000,a["end"]/16000] for a in get_speech_timestamps(x,VadOptions(threshold=.35,min_silence_duration_ms=500,speech_pad_ms=120))]
g=[]
for a,b in v:
    if g and b-g[-1][0]<14 and a-g[-1][1]<.9: g[-1][1]=b
    else: g.append([a,b])
M=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=6); out=[]
for a,b in g:
    c=x[max(0,int((a-.1)*16000)):int((b+.15)*16000)]; c=c*.6/max(1e-4,np.abs(c).max()); z=max(0,a-.1)
    f=lambda p:list(M.transcribe(c,language="en",initial_prompt=p,word_timestamps=True,condition_on_previous_text=False,beam_size=3,temperature=0,max_new_tokens=110)[0])
    S=f(P); t=[s.text.strip().lower() for s in S]
    if len(set(t))<len(t) or any(s.compression_ratio>2.1 for s in S): S=f("Nepali in Roman letters mixed with English.")   # repeated sentence = invented from the prompt
    for s in S:
        out+=[[round(z+float(q.start),2),round(z+float(q.end),2),q.word.strip(),round(float(q.probability),2)] for q in s.words if q.word.strip()]
json.dump(out,open(sys.argv[3],"w"),ensure_ascii=False); print(len(g),"chunks",len(out),"words")

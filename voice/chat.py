import json, os, re, difflib, numpy as np, soundfile as sf, torch
_l=torch.load
torch.load=lambda *a,**k:_l(*a,**{**k,"map_location":"cpu"})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
from faster_whisper import WhisperModel
os.makedirs("voice/chat",exist_ok=True)
c=C.from_pretrained(device=torch.device("cpu"))
w=WhisperModel("medium",compute_type="int8")
norm=lambda s:re.sub(r"[^\u0900-\u097fa-zA-Z0-9]","",s).replace("\u093c","")
rep={}
for key,text in json.load(open("voice/lines.json",encoding="utf-8")).items():
    parts=[p for p in re.split(r"(?<=[।!?])\s+",text) if p]
    out=[];rep[key]=[]
    for p in parts:
        best=None
        for seed in (1,2,3):
            torch.manual_seed(seed)
            a=c.generate(p,language_id="hi").squeeze().numpy()
            sf.write("/tmp/s.wav",a,c.sr)
            heard=" ".join(s.text for s in w.transcribe("/tmp/s.wav",language="hi")[0])
            score=difflib.SequenceMatcher(None,norm(p),norm(heard)).ratio()
            if best is None or score>best[0]: best=(score,a,heard)
            if score>0.85: break
        out+=[best[1],np.zeros(int(c.sr*.25),np.float32)]
        rep[key].append({"text":p,"heard":best[2],"score":round(best[0],2)})
        print(key,best[0],best[2],flush=True)
    sf.write(f"voice/chat/{key}.wav",np.concatenate(out),c.sr)
json.dump(rep,open("voice/chat/report.json","w"),ensure_ascii=False,indent=1)

import sys, os
os.makedirs("voice/samples", exist_ok=True)
T="क्रिसमस स्पेशल ऑफ़र! मोबाइल रिपेयर पर दो सौ रुपये तक की छूट, और टीवी रिपेयर पर पाँच सौ रुपये तक की छूट। आज ही द फ्यूचर टेक्नोलॉजी आइए।"
m=sys.argv[1]
import soundfile as sf
if m=="kokoro":
    from kokoro import KPipeline
    import numpy as np
    p=KPipeline(lang_code="h")
    for v in ["hf_alpha","hf_beta","hm_omega"]:
        a=np.concatenate([np.asarray(x[2]) for x in p(T,voice=v,speed=0.95)])
        sf.write(f"voice/samples/kokoro_{v}.wav",a,24000)
elif m=="chatterbox":
    import torch
    _l=torch.load
    torch.load=lambda *a,**k:_l(*a,**{**k,"map_location":"cpu"})
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
    c=C.from_pretrained(device=torch.device("cpu"))
    w=c.generate(T,language_id="hi")
    sf.write("voice/samples/chatterbox.wav",w.squeeze().numpy(),c.sr)
else:
    from parler_tts import ParlerTTSForConditionalGeneration as P
    from transformers import AutoTokenizer as A
    n="ai4bharat/indic-parler-tts"
    model=P.from_pretrained(n); tok=A.from_pretrained(n); dt=A.from_pretrained(model.config.text_encoder._name_or_path)
    for s in ["Divya","Rohit"]:
        d=dt(f"{s} speaks in a warm, expressive voice at a moderate pace, very clear audio with no background noise.",return_tensors="pt")
        t=tok(T,return_tensors="pt")
        g=model.generate(input_ids=d.input_ids,attention_mask=d.attention_mask,prompt_input_ids=t.input_ids,prompt_attention_mask=t.attention_mask)
        sf.write(f"voice/samples/indic_{s}.wav",g.cpu().numpy().squeeze(),model.config.sampling_rate)

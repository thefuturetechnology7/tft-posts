import json, os, subprocess, sys, urllib.request
L = json.load(open("voice/lines.json", encoding="utf-8"))
os.makedirs("voice/out", exist_ok=True); os.makedirs("voice/models", exist_ok=True)
base = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"
vj = json.load(urllib.request.urlopen(base + "voices.json"))
hi = sorted(k for k in vj if k.startswith("hi_IN"))
print("Hindi voices:", hi, flush=True)
ok = False
for key in hi:
    files = [f for f in vj[key]["files"] if f.endswith(".onnx") or f.endswith(".onnx.json")]
    for f in files:
        dst = "voice/models/" + os.path.basename(f)
        if not os.path.exists(dst): urllib.request.urlretrieve(base + f, dst)
    model = "voice/models/" + key + ".onnx"
    if not os.path.exists(model): continue
    for name, text in L.items():
        out = f"voice/out/{name}__{key}.wav"
        r = subprocess.run([sys.executable, "-m", "piper", "-m", model, "-f", out], input=text.encode("utf-8"), capture_output=True)
        print(key, name, r.returncode, r.stderr.decode()[-200:], flush=True)
        ok = ok or r.returncode == 0
print("piper ok:", ok)
if not ok: sys.exit(1)

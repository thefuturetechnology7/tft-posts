import json, os, subprocess, sys, urllib.request
L = json.load(open("voice/lines.json", encoding="utf-8"))
os.makedirs("voice/out", exist_ok=True); os.makedirs("voice/models", exist_ok=True)
base = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"
vj = json.load(urllib.request.urlopen(base + "voices.json"))
WANT = ["hi_IN-pratham-medium"]
ok = False
for key in WANT:
    if key not in vj: print("missing", key); continue
    for f in [f for f in vj[key]["files"] if f.endswith(".onnx") or f.endswith(".onnx.json")]:
        dst = "voice/models/" + os.path.basename(f)
        if not os.path.exists(dst): urllib.request.urlretrieve(base + f, dst)
    model = "voice/models/" + key + ".onnx"
    for name, text in L.items():
        out = f"voice/out/{name}__{key}.wav"
        if os.path.exists(out): ok = True; continue
        cmd = [sys.executable, "-m", "piper", "-m", model, "-f", out]
        r = subprocess.run(cmd + ["--length-scale", "1.08", "--noise-scale", "0.5", "--noise-w-scale", "0.6"], input=text.encode("utf-8"), capture_output=True)
        if r.returncode != 0:
            print("flags failed, retry plain:", r.stderr.decode()[-200:], flush=True)
            r = subprocess.run(cmd, input=text.encode("utf-8"), capture_output=True)
        print(key, name, r.returncode, flush=True)
        ok = ok or r.returncode == 0
print("piper ok:", ok)
if not ok: sys.exit(1)

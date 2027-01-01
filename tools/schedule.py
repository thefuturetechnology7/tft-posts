import json, sys
sys.path.insert(0, "tools")
from spec import V
L = json.load(open("reels/reels.json", encoding="utf-8"))
slots = [i for i, x in enumerate(L) if x["file"].startswith("f") and x["date"] >= "2027-01-23"]
assert len(slots) == len(V) == 28, (len(slots), len(V))
cta = ["📤 Ye video share karein, kisi ke kaam aayegi.", "📌 Ye video save karein, zaroorat par kaam aayegi.", "💬 Aapke saath aisa hua hai? Comment me batayein."]
local = ["#Murlipura", "#SikarRoadJaipur", "#JaipurTech"]
emoji = {"phone": "📱", "laptop": "💻", "tv": "📺", "pc": "🖥️"}
for n, (i, v) in enumerate(zip(slots, V)):
    L[i] = {"date": L[i]["date"], "file": v["id"] + ".mp4", "caption":
        f"{v['title']} {emoji[v['art']]} {v['tip']}. Dikkat bani rahe to hamare paas laayein.\n\n{cta[n%3]}\n\n"
        "🛠️ Computer, Laptop, Mobile, TV Repair | 🎮 Gaming PC Build\n\n"
        "📍 THE FUTURE TECHNOLOGY, E-94 Shop No. 5, Yuvanshu Residency, near R.K Furniture, Murlipura Scheme, Sikar Road, Jaipur, Rajasthan\n📞 Call / WhatsApp: 9887753725\n\n"
        f"#TheFutureTechnology #Jaipur #{v['tags'][0]} #{v['tags'][1]} {local[n%3]}"}
json.dump(L, open("reels/reels.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(L[slots[0]]["date"], L[slots[0]]["file"], L[-1]["date"], L[-1]["file"], len(L))

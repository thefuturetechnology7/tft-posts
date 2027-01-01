import json, sys, datetime as dt
sys.path.insert(0, "tools")
from spec7 import V
L = json.load(open("reels/reels.json", encoding="utf-8"))
assert max(x["date"] for x in L) == "2027-03-06" and not any(x["file"] == "v113.mp4" for x in L)
cta = ["📤 Ye video share karein, kisi ke kaam aayegi.", "📌 Ye video save karein, zaroorat par kaam aayegi.", "💬 Aapke saath aisa hua hai? Comment me batayein."]
local = ["#Murlipura", "#SikarRoadJaipur", "#JaipurTech"]
emoji = {"phone": "📱", "laptop": "💻", "tv": "📺", "pc": "🖥️"}
for n, v in enumerate(V):
    L.append({"date": (dt.date(2027, 3, 7) + dt.timedelta(n // 2)).isoformat(), "file": v["id"] + ".mp4", "caption":
        f"{v['title']} {emoji[v['art']]} {v['tip']}. Dikkat bani rahe to hamare paas laayein.\n\n{cta[n%3]}\n\n"
        "🛠️ Computer, Laptop, Mobile, TV Repair | 🎮 Gaming PC Build\n\n"
        "📍 THE FUTURE TECHNOLOGY, E-94 Shop No. 5, Yuvanshu Residency, near R.K Furniture, Murlipura Scheme, Sikar Road, Jaipur, Rajasthan\n📞 Call / WhatsApp: 9887753725\n\n"
        f"#TheFutureTechnology #Jaipur #{v['tags'][0]} #{v['tags'][1]} {local[n%3]}"})
json.dump(L, open("reels/reels.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(L[-1]["date"], L[-1]["file"], len(L))

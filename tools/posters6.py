"""New posters p184+ (2160x2160) and their 1080x1920 stories. Run from repo root."""
import json, glob
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FB = glob.glob("/usr/share/fonts/**/Poppins-Bold.ttf", recursive=True)[0]
# title | label | hook | 4 rows
RAW = """
Ctrl + A Selects All|SHORTCUT|Sab kuch ek saath select karein.|Press Ctrl + A|All items get selected|Then Ctrl + C to copy|Works in most apps
Windows + I|SHORTCUT|Settings turant kholein.|Press Windows and I|Settings open at once|Update Windows here|Check storage here
Two Step Login|SECURITY TIP|Account par doosra taala lagayein.|Turn it on in settings|Use an authenticator app|Keep backup codes safe|Never share any code
Selling Your Old Phone?|MOBILE TIP|Bechne se pehle data hatayein.|Back up your photos|Sign out of accounts|Remove SIM and card|Then factory reset
Clean Your Camera Lens|MOBILE TIP|Dhundhli photo? Lens saaf karein.|Use a soft dry cloth|Wipe very gently|No water or spray|Check the cover too
Where Is Your Router?|WI-FI TIP|Router sahi jagah rakhein.|Keep it in the open|Place it higher up|Away from thick walls|Restart if it hangs
What Is BIOS?|TECH BASICS|Computer chalu hote hi kya chalta hai?|Starts before Windows|Checks your hardware|Finds the boot drive|Change with care
What Is a Motherboard?|TECH BASICS|Computer ka main board.|Connects every part|Holds CPU and RAM|Has ports and slots|Keep it dust free
Turn On Find My Device|MOBILE TIP|Phone kho jaye to dhoondhna aasan.|Switch it on today|Keep location on|Know your account login|Lock the phone if lost
What Is Cloud Storage?|TECH BASICS|Files internet par bhi rakh sakte hain.|Saves a copy online|Open on any device|Needs internet|Protect your password
Remove Unused Apps|PHONE CARE|Faltu apps jagah ghertein hain.|Check app list monthly|Uninstall what you skip|Frees up storage|Fewer background tasks
Rest Your Eyes|HEALTHY HABIT|Screen se thoda break lijiye.|Look far every 20 minutes|Blink often|Reduce screen glare|Take short walks
Monitor at Eye Level|DESK SETUP|Gardan ko aaram dijiye.|Top near eye height|Sit an arm away|Feet flat on floor|Good light in room
Private Browsing Keys|SHORTCUT|Ctrl + Shift + N|Opens a private window|In Chrome browser|History is not saved|Sites can still see you
Emoji on Your PC|SHORTCUT|Windows + . dabayein.|Opens emoji panel|Pick and insert|Works in chats|Try it today
Label Your Cables|DESK TIP|Kaunsi taar kiski hai?|Tag both ends|Use tape and a pen|Easier to repair|Less tangle
Use a Surge Protector|POWER TIP|Bijli ke jhatke se bachav.|Choose a good brand|Do not overload it|Replace if damaged|Helps guard devices
Keep Your Bill Safe|SMART TIP|Warranty ke liye bill zaroori hai.|Photograph the bill|Note the purchase date|Keep the warranty card|Check terms first
Note the Serial Number|SMART TIP|Serial number likh kar rakhein.|Found on the back label|Save it in your notes|Useful for warranty|Useful if lost
Public Charging Points|SAFETY TIP|Anjaan USB se savdhaan.|Carry your own charger|Use a wall socket|Do not allow data access|A power bank helps
Summer Is Coming|DEVICE CARE|Garmi me devices ka dhyan.|No direct sunlight|Never leave in a car|Keep vents open|Clean dust now
Exam Time Laptop Check|STUDENT TIP|Padhai ke beech laptop na ruke.|Back up your notes|Test the charger|Free some storage|Get noises checked
Speaker Care|DEVICE CARE|Saaf awaaz ke liye.|Keep dust away|Avoid full volume|Keep away from water|Do not poke the mesh
Lock the Screen Automatically|SECURITY TIP|Screen apne aap lock ho.|Set a short timer|Use a strong PIN|Hide message previews|Protects your data
Update Your Browser|SECURITY TIP|Purana browser khatra ban sakta hai.|Check for updates|Restart the browser|Remove unknown add-ons|Use official sites only
Check the Link First|SCAM ALERT|Har link par click na karein.|Read the web address|Beware of urgency|Never enter OTP there|Ask if unsure
Keep Drinks Away|DEVICE CARE|Keyboard ke paas chai nahi.|Use a separate spot|Close the bottle cap|If spilled, switch off|Get it checked soon
Upgrade or Replace?|BUYING ADVICE|Naya lein ya upgrade karein?|Check the age|List what feels slow|Ask for a diagnosis|Then decide calmly
"""
T = [l.split("|") for l in RAW.strip().split("\n")]
assert all(len(t) == 7 for t in T)
THEMES = [((16,42,30),(30,74,54),(128,226,170)), ((44,16,48),(74,34,80),(255,182,238)), ((27,24,66),(52,48,122),(196,186,255)),
          ((9,38,58),(20,70,104),(128,214,255)), ((56,28,10),(104,56,24),(255,192,128))]
W = 2160
def font(s): return ImageFont.truetype(FB, s)
def text(d, xy, t, size, fill, maxw):
    while font(size).getlength(t) > maxw: size -= 2
    d.text(xy, t, font=font(size), fill=fill, anchor="mm")
def poster(i, t):
    title, label, hook, *rows = t
    bg, card, acc = THEMES[i % len(THEMES)]
    im = Image.new("RGB", (W, W), bg); d = ImageDraw.Draw(im)
    text(d, (1080,140), "THE FUTURE TECHNOLOGY", 118, acc, 1950)
    d.rounded_rectangle([660,240,1500,360], 60, outline=acc, width=7); text(d, (1080,302), label, 60, (255,255,255), 760)
    text(d, (1080,520), title, 160, (255,255,255), 1980)
    for k, r in enumerate(rows):
        y = 700 + k*222
        d.rounded_rectangle([180,y,1980,y+188], 60 if i%2 else 24, fill=card)
        d.ellipse([220,y+44,320,y+144], fill=acc); d.text((270,y+96), str(k+1), font=font(54), fill=bg, anchor="mm")
        text(d, (1130,y+96), r, 82, (255,255,255), 1550)
    d.rectangle([0,1610,W,1765], fill=(255,255,255))
    text(d, (1080,1688), "Computer • Laptop • Mobile • TV Repair • Gaming PC Build", 70, bg, 2060)
    d.rectangle([0,1765,W,W], fill=acc)
    text(d, (1080,1860), "Call / WhatsApp: 9887753725", 104, bg, 2000)
    text(d, (1080,1980), "E-94 Shop No. 5, Yuvanshu Residency, near R.K Furniture", 60, bg, 2000)
    text(d, (1080,2062), "Murlipura Scheme, Sikar Road, Jaipur, Rajasthan", 60, bg, 2000)
    return im
def story(im):
    b = im.resize((1920,1920)).crop((420,0,1500,1920)).filter(ImageFilter.GaussianBlur(40))
    b = ImageEnhance.Brightness(b).enhance(0.45); b.paste(im.resize((1080,1080), Image.LANCZOS), (0,420)); return b
if __name__ == "__main__":
    P = json.load(open("posts/posts.json", encoding="utf-8"))
    have = " ".join(x["caption"] for x in P)
    assert len(P) == 183 and not [t[0] for t in T if f"\n\n{t[0]} | " in have]
    cta = ["💬 Aapke saath aisa hua hai? Comment me batayein.", "📌 Ye post save kar lijiye, kaam aayegi.", "➕ Aisi aur tech tips ke liye follow karein."]
    local = ["#Murlipura", "#SikarRoadJaipur", "#JaipurTech"]
    base = P[-1]["caption"]; mid = base[base.index("🛠️"):base.index("#TheFuture")]
    for i, t in enumerate(T):
        name = f"p{184+i}.jpg"; im = poster(i, t)
        im.save("posts/"+name, quality=90); story(im).save("stories/"+name, quality=90)
        P.append({"file": name, "caption": f"{t[2]}\n\n{t[0]} | The Future Technology\n\n{cta[i%3]}\n\n{mid}#TheFutureTechnology #Jaipur #ComputerRepair #TechTips {local[i%3]}"})
    json.dump(P, open("posts/posts.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
    sheet = Image.new("RGB", (2160, 2520))
    for i in range(len(T)): sheet.paste(Image.open(f"posts/p{184+i}.jpg").resize((360,360)), ((i%6)*360, (i//6)*360))
    sheet.crop((0,0,2160,1800)).save("/home/claude/work3/ps.jpg")
    print(len(T), len(P))

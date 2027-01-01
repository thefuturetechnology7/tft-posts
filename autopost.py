import json, os, sys, time, datetime as dt
import urllib.request, urllib.parse, urllib.error

IG = "17841452701153166"
PAGE = "111311528482664"
FB_FIRST = 58   # posts 1-57 are already scheduled on Facebook up to 27 December
API = "https://graph.facebook.com/"
RAW = "https://raw.githubusercontent.com/thefuturetechnology7/tft-posts/main/posts/"
STORY = "https://raw.githubusercontent.com/thefuturetechnology7/tft-posts/main/stories/"
FEST_STORY = "https://raw.githubusercontent.com/thefuturetechnology7/tft-posts/main/festival_stories/"
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
START = dt.date(2026, 11, 30)   # first day uses p02 and p03

def call(path, data=None, token=None, **query):
    url = API + path + ("?" + urllib.parse.urlencode(query) if query else "")
    req = urllib.request.Request(url, urllib.parse.urlencode(data).encode() if data else None,
                                 {"Authorization": "Bearer " + (token or os.environ["IG_ACCESS_TOKEN"].strip())})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Meta error {e.code}: {e.read().decode()[:500]}")

def due(now, total):
    """Post numbers (1-based) whose time has come today."""
    day = (now.date() - START).days
    if day < 0:
        return []
    slots = [s for s, hour in enumerate((14, 19)) if now.hour >= hour]
    return [day * 2 + s + 2 for s in slots]      # past the last poster, pick() repeats old ones

def again(item, date):
    """Backup repeat of old content; the date keeps the caption new, so duplicate checks still work."""
    return dict(item, caption=f"\u267b\ufe0f Dobara dekhiye ({date:%d-%m-%Y})\n\n" + item["caption"])

def pick(posts, n):
    """Poster number n; once new posters run out, old ones come back in order."""
    if n <= len(posts):
        return posts[n - 1]
    return again(posts[(n - len(posts) - 1) % len(posts)], START + dt.timedelta((n - 2) // 2))

def facebook(posts):
    todo = [n for n in due(dt.datetime.now(IST), len(posts)) if n >= FB_FIRST]
    if not todo:
        print("Facebook: nothing due")
        return
    token = call(PAGE, fields="access_token")["access_token"]
    recent = call(PAGE + "/published_posts", token=token, fields="message", limit=100).get("data", [])
    seen = {m.get("message", "").strip() for m in recent}
    todo = [n for n in todo if pick(posts, n)["caption"].strip() not in seen]
    if todo:
        p = pick(posts, todo[0])
        r = call(PAGE + "/photos", {"url": RAW + p["file"], "caption": p["caption"]}, token=token)
        print("Facebook posted", p["file"], r.get("post_id"))

def instagram_story(url):
    box = call(IG + "/media", {"media_type": "STORIES", "image_url": url})["id"]
    for _ in range(30):
        status = call(box, fields="status_code")["status_code"]
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            sys.exit("Instagram story failed: " + status)
        time.sleep(5)
    print("Instagram story posted", call(IG + "/media_publish", {"creation_id": box})["id"])

def facebook_story(url):
    token = call(PAGE, fields="access_token")["access_token"]
    photo = call(PAGE + "/photos", {"url": url, "published": "false"}, token=token)["id"]
    print("Facebook story posted", call(PAGE + "/photo_stories", {"photo_id": photo}, token=token).get("post_id"))

def stories(file, base=None):
    """Share a poster as a story on both accounts; a story problem never stops the posts."""
    for post in (instagram_story, facebook_story):
        try:
            post((base or RAW) + file)
        except (Exception, SystemExit) as e:
            print(f"::warning::{post.__name__} {file}: {e}")

def instagram():
    posts = json.load(open("posts/posts.json", encoding="utf-8"))
    me = call(IG, fields="username")
    print("Token OK for", me.get("username"))
    if os.environ.get("MODE") == "check":
        limit = call(IG + "/content_publishing_limit", fields="quota_usage")
        print("Publishing permission OK", limit)
        granted = {x["permission"] for x in call("me/permissions").get("data", []) if x["status"] == "granted"}
        missing = {"pages_manage_posts", "pages_read_engagement", "pages_show_list"} - granted
        print("Facebook permissions missing:", sorted(missing) if missing else "none")
        token = call(PAGE, fields="access_token")["access_token"]
        call(PAGE + "/published_posts", token=token, fields="message", limit=1)
        print("Facebook page access OK")
        call(PAGE + "/video_reels", token=token, fields="description", limit=1)
        print("Facebook reels access OK")
        return
    recent = call(IG + "/media", fields="caption", limit=100).get("data", [])
    seen = {m.get("caption", "").strip() for m in recent}
    todo = [n for n in due(dt.datetime.now(IST), len(posts)) if pick(posts, n)["caption"].strip() not in seen]
    if not todo:
        print("Nothing due")
        return
    n = todo[0]          # one post per run
    p = pick(posts, n)
    box = call(IG + "/media", {"image_url": RAW + p["file"], "caption": p["caption"]})["id"]
    for _ in range(30):
        status = call(box, fields="status_code")["status_code"]
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            sys.exit("Image processing failed: " + status)
        time.sleep(5)
    else:
        sys.exit("Image processing timed out")
    print("Posted", p["file"], call(IG + "/media_publish", {"creation_id": box})["id"])
    stories(p["file"], STORY)
    if len(posts) - n < 6:
        print("::warning::Posters are about to run out")

REELS = "https://raw.githubusercontent.com/thefuturetechnology7/tft-posts/main/reels/"

def with_backup(items, today):
    """After the last new reel, repeat old voice reels (2 a day) so posting never stops."""
    last = max(dt.date.fromisoformat(x["date"]) for x in items)
    pool = [x for x in items if x["file"][0] == "v" or x["file"] == "g02.mp4"]
    extra = []
    for back in (2, 1, 0):
        d = today - dt.timedelta(back)
        if d > last:
            k = ((d - last).days - 1) * 2
            extra += [dict(again(pool[(k + i) % len(pool)], d), date=d.isoformat()) for i in (0, 1)]
    return items + extra

def reels_due(now):
    """Reels of today (first from 11:00, second from 19:00 IST) plus any missed in the last two days."""
    out = []
    items = with_backup(json.load(open("reels/reels.json", encoding="utf-8")), now.date())
    for ages, limit in (((2, 1), 99), ((0,), sum(now.hour >= h for h in (14, 19)))):
        day = [x for x in items if (now.date() - dt.date.fromisoformat(x["date"])).days in ages]
        out += day[:limit]
    return out

def instagram_reel(r):
    recent = call(IG + "/media", fields="caption", limit=100).get("data", [])
    if r["caption"].strip() in {m.get("caption", "").strip() for m in recent}:
        return
    box = call(IG + "/media", {"media_type": "REELS", "video_url": REELS + r["file"],
                               "caption": r["caption"], "share_to_feed": "true"})["id"]
    for _ in range(60):
        status = call(box, fields="status_code")["status_code"]
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            sys.exit("Instagram reel processing failed: " + status)
        time.sleep(10)
    else:
        sys.exit("Instagram reel processing timed out")
    print("Instagram reel posted", r["file"], call(IG + "/media_publish", {"creation_id": box})["id"])

def facebook_reel(r):
    token = call(PAGE, fields="access_token")["access_token"]
    recent = call(PAGE + "/video_reels", token=token, fields="description", limit=50).get("data", [])
    if r["caption"].strip() in {m.get("description", "").strip() for m in recent}:
        return
    start = call(PAGE + "/video_reels", {"upload_phase": "start"}, token=token)
    req = urllib.request.Request(start["upload_url"], b"",
                                 {"Authorization": "OAuth " + token, "file_url": REELS + r["file"]})
    with urllib.request.urlopen(req, timeout=300) as resp:
        print("Facebook reel upload", json.load(resp))
    call(PAGE + "/video_reels", {"upload_phase": "finish", "video_id": start["video_id"],
                                 "video_state": "PUBLISHED", "description": r["caption"]}, token=token)
    print("Facebook reel submitted", r["file"], start["video_id"])

def reels():
    failed = []
    for r in reels_due(dt.datetime.now(IST)):
        for post in (instagram_reel, facebook_reel):
            try:
                post(r)
            except (Exception, SystemExit) as e:
                failed.append(f"{post.__name__} {r['file']}: {e}")
    if failed:
        sys.exit("; ".join(failed))

FEST = "https://raw.githubusercontent.com/thefuturetechnology7/tft-posts/main/festivals/"

def festivals_due(now):
    """Festival posters of today (first one from 14:00, second from 19:00) plus any missed yesterday."""
    out = []
    items = json.load(open("festivals/festivals.json", encoding="utf-8"))
    for age, limit in ((1, 9), (0, sum(now.hour >= h for h in (14, 19)))):
        day = [x for x in items if (now.date() - dt.date.fromisoformat(x["date"])).days == age]
        out += day[:limit]
    return out

def festivals():
    now = dt.datetime.now(IST)
    for x in festivals_due(now):
        try:
            recent = call(IG + "/media", fields="caption", limit=100).get("data", [])
            if x["caption"].strip() not in {m.get("caption", "").strip() for m in recent}:
                box = call(IG + "/media", {"image_url": FEST + x["file"], "caption": x["caption"]})["id"]
                for _ in range(30):
                    status = call(box, fields="status_code")["status_code"]
                    if status == "FINISHED":
                        break
                    if status in ("ERROR", "EXPIRED"):
                        sys.exit("Instagram festival post failed: " + status)
                    time.sleep(5)
                print("Instagram festival posted", x["file"], call(IG + "/media_publish", {"creation_id": box})["id"])
                stories(x["file"], FEST_STORY)
        except (Exception, SystemExit) as e:
            print(f"::warning::Instagram festival {x['file']}: {e}")
        try:
            token = call(PAGE, fields="access_token")["access_token"]
            seen = {m.get("message", "").strip() for m in call(PAGE + "/published_posts", token=token, fields="message", limit=100).get("data", [])}
            if x["caption"].strip() not in seen:
                r = call(PAGE + "/photos", {"url": FEST + x["file"], "caption": x["caption"]}, token=token)
                print("Facebook festival posted", x["file"], r.get("post_id"))
        except (Exception, SystemExit) as e:
            print(f"::warning::Facebook festival {x['file']}: {e}")

def main():
    if os.environ.get("MODE") == "story":      # manual test: today's evening poster
        stories("p03.jpg", STORY)
        return
    instagram()
    if os.environ.get("MODE") != "check":
        facebook(json.load(open("posts/posts.json", encoding="utf-8")))
        reels()
        festivals()

if __name__ == "__main__":
    main()

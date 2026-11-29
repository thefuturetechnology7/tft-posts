import json, os, sys, time, datetime as dt
import urllib.request, urllib.parse, urllib.error

IG = "17841452701153166"
PAGE = "111311528482664"
FB_FIRST = 58   # posts 1-57 are already scheduled on Facebook up to 27 December
API = "https://graph.facebook.com/"
RAW = "https://raw.githubusercontent.com/thefuturetechnology7/tft-posts/main/posts/"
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
    slots = [s for s, hour in enumerate((11, 18)) if now.hour >= hour]
    return [n for n in (day * 2 + s + 2 for s in slots) if n <= total]

def facebook(posts):
    todo = [n for n in due(dt.datetime.now(IST), len(posts)) if n >= FB_FIRST]
    if not todo:
        print("Facebook: nothing due")
        return
    token = call(PAGE, fields="access_token")["access_token"]
    recent = call(PAGE + "/published_posts", token=token, fields="message", limit=100).get("data", [])
    seen = {m.get("message", "").strip() for m in recent}
    todo = [n for n in todo if posts[n - 1]["caption"].strip() not in seen]
    if todo:
        p = posts[todo[0] - 1]
        r = call(PAGE + "/photos", {"url": RAW + p["file"], "caption": p["caption"]}, token=token)
        print("Facebook posted", p["file"], r.get("post_id"))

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
        return
    recent = call(IG + "/media", fields="caption", limit=100).get("data", [])
    seen = {m.get("caption", "").strip() for m in recent}
    todo = [n for n in due(dt.datetime.now(IST), len(posts)) if posts[n - 1]["caption"].strip() not in seen]
    if not todo:
        print("Nothing due")
        return
    n = todo[0]          # one post per run
    p = posts[n - 1]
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
    if len(posts) - n < 6:
        print("::warning::Posters are about to run out")

def main():
    instagram()
    if os.environ.get("MODE") != "check":
        facebook(json.load(open("posts/posts.json", encoding="utf-8")))

if __name__ == "__main__":
    main()

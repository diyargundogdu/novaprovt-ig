import json, os, sys, time, datetime as dt
import requests

TOKEN = "".join(os.environ["IG_TOKEN"].split())
IG = os.environ["IG_USER_ID"].strip()
REPO = os.environ.get("GITHUB_REPOSITORY", "diyargundogdu/novaprovt-ig")
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")
G = "https://graph.facebook.com"
RAW = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/"


def call(method, path, **params):
    params["access_token"] = TOKEN
    r = requests.request(method, f"{G}/{path}", data=params if method == "POST" else None,
                         params=params if method == "GET" else None, timeout=60)
    j = r.json()
    if r.status_code >= 400 or "error" in j:
        sys.exit(f"API error on {path}: {json.dumps(j.get('error', j))}")
    return j


def wait(cid):
    for _ in range(30):
        s = call("GET", cid, fields="status_code").get("status_code")
        if s == "FINISHED":
            return
        if s in ("ERROR", "EXPIRED"):
            sys.exit(f"container {cid} status {s}")
        time.sleep(5)
    sys.exit(f"container {cid} timeout")


def publish(p):
    urls = [RAW + i for i in p["images"]]
    if len(urls) == 1:
        c = call("POST", f"{IG}/media", image_url=urls[0], caption=p["caption"])["id"]
    else:
        kids = []
        for u in urls:
            k = call("POST", f"{IG}/media", image_url=u, is_carousel_item="true")["id"]
            wait(k)
            kids.append(k)
        c = call("POST", f"{IG}/media", media_type="CAROUSEL",
                 children=",".join(kids), caption=p["caption"])["id"]
    wait(c)
    return call("POST", f"{IG}/media_publish", creation_id=c)["id"]


def main():
    force = os.environ.get("POST_ID", "").strip()
    q = json.load(open("queue.json"))
    now = dt.datetime.now(dt.timezone.utc)
    todo = None
    for p in q:
        if p["status"] != "pending":
            continue
        if force:
            if p["id"] == force:
                todo = p
                break
        elif p.get("publish_at") and dt.datetime.fromisoformat(p["publish_at"].replace("Z", "+00:00")) <= now:
            todo = p
            break
    if not todo:
        print("nothing to publish")
        return
    todo["media_id"] = publish(todo)
    todo["status"] = "published"
    todo["published_at"] = now.isoformat()
    json.dump(q, open("queue.json", "w"), indent=2, ensure_ascii=False)
    print("published", todo["id"], todo["media_id"])


main()

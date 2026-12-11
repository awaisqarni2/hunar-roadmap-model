"""Check that every documentation link in the dataset opens. Needs internet.
Run: python check_links.py   (about 1-2 minutes)
YouTube search links are skipped because they are always valid search pages."""
import json, re, glob, urllib.request, concurrent.futures as cf

URL = re.compile(r"https?://[^\s)\]\"']+")
urls = set()
for f in glob.glob("data/*.jsonl"):
    for line in open(f, encoding="utf-8"):
        ex = json.loads(line)
        for m in ex["messages"]:
            if m["role"] == "tool":
                urls |= {u for u in URL.findall(m["content"]) if "youtube.com/results" not in u}


def check(u):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(u, method=method, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                return u, r.status
        except Exception as e:
            code = getattr(e, "code", str(e))
            last = code
    return u, last

with cf.ThreadPoolExecutor(8) as ex:
    res = list(ex.map(check, sorted(urls)))
bad = [(u, c) for u, c in res if c != 200]
print(f"{len(res)} links checked, {len(bad)} need attention")
for u, c in bad:
    print(" ", c, u)
print("Codes 403/429 usually mean the site blocks scripts; open those links in a browser to confirm.")

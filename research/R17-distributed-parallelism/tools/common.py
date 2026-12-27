"""Shared helpers for the R17 source tools. Set R17_CACHE to move the page cache."""
import fcntl, os, re, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CACHE = Path(os.environ.get("R17_CACHE", "/private/tmp/claude-501/-Users-krishna-dev-spelunking/68b50535-ffcc-433b-86f0-8ae8052729d9/scratchpad/r17cache"))
CACHE.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (literature-review script)"}

def get(url, timeout=60, gap=0.0):
    """GET with a cross-process spacing lock per host so parallel agents stay polite."""
    host = re.sub(r"^https?://([^/]+).*", r"\1", url)
    with open(CACHE / f".lock-{host}", "a+") as lock:  # reserve the next slot, release, then wait: first come, first served
        fcntl.flock(lock, fcntl.LOCK_EX)
        lock.seek(0); raw = lock.read().strip()
        slot = max(time.time(), (float(raw) if raw else 0) + gap)
        lock.seek(0); lock.truncate(); lock.write(str(slot)); lock.flush()
    time.sleep(max(0, slot - time.time()))
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()

def key_for(src):
    m = re.search(r"(\d{4}\.\d{4,5})(v\d+)?", src)
    if m and ("arxiv" in src or re.fullmatch(r"\d{4}\.\d{4,5}(v\d+)?", src)): return m.group(1)
    return re.sub(r"[^A-Za-z0-9]+", "-", re.sub(r"^https?://", "", src)).strip("-")[:140]

def norm(t):
    t = t.replace("\u00ad", "").replace("ﬁ", "fi").replace("ﬂ", "fl").replace("ﬀ", "ff").replace("ﬃ", "ffi")
    t = re.sub(r"-\s*\n\s*", "", t)
    return re.sub(r"[^a-z0-9]+", "", t.lower())

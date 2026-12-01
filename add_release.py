#!/usr/bin/env python3
"""add_release.py <ota zip> <sourceforge folder>: prepend the build to scout.json."""
import hashlib, json, os, re, sys, zipfile
zpath, folder = sys.argv[1], sys.argv[2]
name = os.path.basename(zpath)
meta = zipfile.ZipFile(zpath).read('META-INF/com/android/metadata').decode()
ts = int(re.search(r'^post-timestamp=(\d+)', meta, re.M).group(1))
h = hashlib.sha256()
with open(zpath, 'rb') as f:
    for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
entry = {"datetime": ts, "filename": name, "id": h.hexdigest(), "romtype": "UNOFFICIAL",
         "size": os.path.getsize(zpath), "version": "24.0",
         "url": f"https://downloads.sourceforge.net/project/lineageos-scout/{folder}/{name}"}
feed = json.load(open('scout.json'))
feed["response"] = [entry] + [e for e in feed["response"] if e["filename"] != name]
json.dump(feed, open('scout.json', 'w'), indent=2); print(json.dumps(entry))

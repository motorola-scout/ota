#!/usr/bin/env python3
"""add_release.py <ota zip> <sourceforge folder>: add a build to scout.json.

Feed format: the LineageOS 24 (Kotlin) Updater, see packages/apps/Updater README:
a JSON list of {datetime, type, version, files:[{filename, os_patch_level,
os_sdk_level, ota_property_files, sha256, size, url}]}. Updates without
os_sdk_level are treated as SDK 0 and dropped by the app.
"""
import hashlib, json, os, sys, zipfile
zpath, folder = sys.argv[1], sys.argv[2]
name = os.path.basename(zpath)
meta = dict(l.split('=', 1) for l in zipfile.ZipFile(zpath).read('META-INF/com/android/metadata').decode().splitlines() if '=' in l)
h = hashlib.sha256()
with open(zpath, 'rb') as f:
    for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
entry = {"datetime": int(meta['post-timestamp']), "type": "unofficial", "version": "24.0",
         "files": [{"filename": name, "os_patch_level": meta['post-security-patch-level'],
                    "os_sdk_level": int(meta['post-sdk-level']),
                    "ota_property_files": meta['ota-property-files'].strip(),
                    "sha256": h.hexdigest(), "size": os.path.getsize(zpath),
                    "url": f"https://downloads.sourceforge.net/project/lineageos-scout/{folder}/{name}"}]}
try:
    feed = json.load(open('scout.json'))
    if isinstance(feed, dict): feed = []          # old classic-Updater format
except FileNotFoundError:
    feed = []
feed = [entry] + [e for e in feed if e["files"][0]["filename"] != name]
json.dump(feed, open('scout.json', 'w'), indent=2); print(json.dumps(entry))

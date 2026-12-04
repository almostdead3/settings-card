#!/usr/bin/env python3
"""Make OnePlus' Google-tile card-layout check also match the new
Play services key (top_level_google). Keeps the old class-based match.

Usage: python3 fix_google_tile.py <path to DashboardFragment.smali | decoded Settings dir>
(a decoded dir is searched in all smali* folders)"""
import sys, pathlib

arg = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else
                   "Settings_src/smali/com/android/settings/dashboard/DashboardFragment.smali")
if arg.is_dir():
    hits = [d / "com/android/settings/dashboard/DashboardFragment.smali"
            for d in arg.iterdir() if d.is_dir() and d.name.startswith("smali")]
    hits = [p for p in hits if p.exists()]
    if len(hits) != 1:
        sys.exit("expected exactly one DashboardFragment.smali, found %d" % len(hits))
    path = hits[0]
else:
    path = arg
s = open(path, encoding="utf-8").read()

old = '''    const-string v7, "com.google.android.gms.app.settings"

    invoke-virtual {v6, v7}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v6

    if-eqz v6, :cond_7
'''

new = '''    const-string v7, "com.google.android.gms.app.settings"

    invoke-virtual {v6, v7}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v7

    if-nez v7, :cond_gms_card

    const-string v7, "top_level_google"

    invoke-virtual {v6, v7}, Ljava/lang/String;->contains(Ljava/lang/CharSequence;)Z

    move-result v6

    if-eqz v6, :cond_7

    :cond_gms_card
'''

if "cond_gms_card" in s:
    print("already patched")
    sys.exit(0)
if s.count(old) != 1:
    sys.exit("pattern not found exactly once (found %d); not patched" % s.count(old))
open(path, "w", encoding="utf-8").write(s.replace(old, new))
print("patched", path)

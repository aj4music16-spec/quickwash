#!/usr/bin/env python3
"""Cut plan for OS01 (DetailerOS "How much for a full detail?"). Reads the Scribe word timings of the VO take and writes
tools/cues.json: VO placement, word times on the film clock, picture cuts (snapped to frames) and caption groups.
Usage: python3 -I tools/plan.py"""
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FPS = 30; VO_FILE = "vo_t1"; VO_AT = 0.35          # the take starts 0.35 s into the film
FILM_END = 23.5
W = [w for w in json.load(open(f"assets/audio/vo/{VO_FILE}.words.json"))["words"] if w["type"] == "word"]
words = [{"w": w["text"], "start": round(w["start"] + VO_AT, 3), "end": round(w["end"] + VO_AT, 3)} for w in W]
def on(txt, n=1):                       # onset of the n-th word whose text starts with txt
    k = 0
    for w in words:
        if w["w"].lower().strip(",.").startswith(txt.lower()):
            k += 1
            if k == n: return w["start"]
    raise KeyError(txt)
snap = lambda t: round(round(t * FPS) / FPS, 4)
cuts = {                                 # shot id -> film start (s); every footage cut sits on a spoken word
    "hook": 0.0,
    "t1": snap(on("piece")),             # teach: carpet scrub
    "t2": snap(on("Show")),              # teach: foam cannon
    "u1": snap(on("Here's")),            # storefront package card
    "u2": 12.6, "u3": 14.2, "u4": 16.4,  # create booking: package / scroll to checkout / total + Notify via SMS
    "end": 18.4,
}
points = {"included": snap(on("included")), "total": snap(on("total")), "next": snap(on("next"))}
groups = [("When someone asks what a full detail costs,", "When", 1), ("don't make them piece it together", "don't", 1),
          ("from five messages.", "from", 1), ("Show what's included,", "Show", 1), ("the total, and what to do next.", "the", 2),
          ("Here's what that looks like in DetailerOS.", "Here's", 1)]
caps = []
for i, (txt, first, n) in enumerate(groups):
    a = snap(on(first, n)); caps.append({"text": txt, "from": a})
for i, c in enumerate(caps):
    nxt = caps[i + 1]["from"] if i + 1 < len(caps) else None
    last_end = words[-1]["end"] if nxt is None else None
    c["to"] = nxt if nxt is not None else snap(last_end + 0.6)
json.dump({"fps": FPS, "film_end": FILM_END, "vo": {"file": VO_FILE, "at": VO_AT}, "cuts": cuts, "points": points,
           "captions": caps, "words": words}, open("tools/cues.json", "w"), indent=1)
print(json.dumps({"cuts": cuts, "points": points, "captions": [(c["from"], c["to"], c["text"]) for c in caps]}, indent=1))

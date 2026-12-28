"""Spoken lines from films.json: S = captions, D = optional same-word-count copy in another script, used only for timing."""
import json, os
_F = json.load(open(os.path.join(os.path.dirname(__file__), "..", "films.json")))
S = {int(n): [tuple(x) for x in f["lines"]] for n, f in _F.items()}
D = {int(n): f["timing_lines"] for n, f in _F.items() if f.get("timing_lines")}

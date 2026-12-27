#!/usr/bin/env python3
"""data/players.json -> dex-data.js (file:// 에서도 로드되도록 window.KBO_DATA 로 임베드)"""
import json, pathlib
r = pathlib.Path(__file__).resolve().parent.parent
d = json.load(open(r/"data/players.json", encoding="utf-8"))
ids = [p["id"] for p in d["players"]]
assert len(ids) == len(set(ids)), "id 중복"
(r/"dex-data.js").write_text("window.KBO_DATA=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
print("ok", len(ids), "players")

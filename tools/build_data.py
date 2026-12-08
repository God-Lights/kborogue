#!/usr/bin/env python3
"""data/*.json -> game-data.js (file:// 에서도 로드되도록 window.KBO_DATA 로 임베드)"""
import json, pathlib
r = pathlib.Path(__file__).resolve().parent.parent
t = json.load(open(r/"data/types.json", encoding="utf-8"))
s = json.load(open(r/"data/skills.json", encoding="utf-8"))
t["skills"] = s
t["players"] = json.load(open(r/"data/players.json", encoding="utf-8"))
(r/"game-data.js").write_text("window.KBO_DATA=" + json.dumps(t, ensure_ascii=False) + ";\n", encoding="utf-8")
print("ok", len(s), "skills")

#!/usr/bin/env python3
"""시드 선수 생성 (가상 선수). data/players.json 을 직접 편집하거나 이 스크립트를 다시 돌려 초기화."""
import json, random, pathlib
random.seed(1982)
r = pathlib.Path(__file__).resolve().parent.parent
TEAMS = ["두산","LG","SSG","KIA","삼성","롯데","한화","NC","KT","키움"]
SUR = "김이박최정강조윤장임한오서신권황안송류홍".replace(" ","")
GIV = ["민수","재현","도윤","서준","현우","지훈","태양","승민","준영","동혁","성호","우진","상철","기범","대호","찬영","윤재","건우","시우","하준","정민","영찬","병헌","수혁"]
POS = ["투수","투수","투수","포수","내야수","내야수","외야수","외야수"]
used=set(); out=[]
def name():
    while True:
        n=random.choice(SUR)+random.choice(GIV)
        if n not in used: used.add(n); return n
def R(a,b): return random.randint(a,b)
for ti,t in enumerate(TEAMS):
    for i,pos in enumerate(POS):
        star = (i==0)                      # 팀당 에이스 1명 = 스타
        pit = pos=="투수"
        p = dict(id=f"{ti:02d}-{i:02d}", name=name(), team=t, pos=pos, number=R(1,99), rarity="star" if star else "common")
        lo = 80 if star else 55
        p.update(
            hp=R(135,165)+(25 if pit else 0)+(15 if star else 0),
            atk=R(lo,lo+17),
            **{"def":R(50,75)+(10 if pos=="포수" else 0)},
            spd=R(45,75)+(8 if pos=="외야수" else 0)-(8 if pos in("투수","포수") else 0),
            mnt=R(45,75)+(8 if star else 0))
        out.append(p)
(r/"data/players.json").write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding="utf-8")
print(len(out),"players")

#!/usr/bin/env python3
"""data/records.json(통산·연도별·수비·수상) -> data/players.json 의 ab(능력치 6개), ovr, grade.
통산 50% + 최근 3년(5:3:2) 50%. 표본이 적으면 대체 선수 수준으로 끌어내린다. 레전드는 전성기 5시즌 기준."""
import json, math, pathlib, statistics as st
R = pathlib.Path(__file__).resolve().parent.parent
D = json.load(open(R/"data/players.json", encoding="utf-8")); REC = json.load(open(R/"data/records.json", encoding="utf-8"))
YEAR = D["season"] - 1
STAR = 81                                                        # 이 OVR 이상이면 스타
ABROAD = {"류현진", "양현종", "김현수", "고우석"}                # 전설 = KBO에서 해외로 진출했던 선수
W_BAT = {"파워":.25,"정확":.26,"선구":.13,"인내":.07,"주루":.10,"수비":.19}
W_PIT = {"구위":.24,"제구":.17,"안정":.32,"장타억제":.09,"위기":.08,"체력":.10}
# KBO 첫 시즌 선수: 해외 기록을 보고 직접 정한 추정치
EST = {
 "수아레즈":(82,68,73,68,70,68),"벡":(72,76,75,70,71,70),"리차드슨":(84,60,71,82,68,63),"이와시타":(75,70,72,70,70,64),"마타":(86,63,77,76,71,68),
 "왓슨":(79,74,78,74,72,66),"숄튼스":(72,76,77,70,72,74),"알렉산더":(66,78,74,76,71,76),"로렌젠":(73,76,77,65,73,84),"소프":(72,72,68,66,68,54),"후쿠타니":(62,82,75,74,71,74),
 "하인즈":(88,73,68,52,82,72),"페어차일드":(80,76,74,64,84,83),"줄리엔":(74,70,86,56,62,62)}

def num(s):
    s = str(s).replace(",", "")
    if s in ("-", ""): return 0.0
    p = s.split(); v = 0.0
    for x in p: v += (int(x[0])/int(x[2]) if "/" in x else float(x))
    return v
clamp = lambda x, a, b: max(a, min(b, x))
soft = lambda x, at, r: at + (x-at)*r if x > at else x             # 최상위권이 99에 몰리지 않게
def seasons(r): return [dict(zip(r["cols"], [s[0], s[1]] + [num(x) for x in s[2:]])) for s in r["seasons"]]
def add(rows, w=None):
    o = {}
    for i, s in enumerate(rows):
        for k, v in s.items():
            if isinstance(v, float): o[k] = o.get(k, 0) + v*(w[i] if w else 1)
    return o
def blend(r, legend, vol, best):
    """(통산 합계, 최근 합계). 레전드는 둘 다 전성기 5시즌"""
    s = [x for x in seasons(r) if x[vol] > 0]
    if legend:
        top = add(sorted((x for x in s if x[vol] >= 300), key=best, reverse=True)[:5]); return top, top
    rec = [x for x in s if YEAR-2 <= int(x["연도"]) <= YEAR]
    return add(s), add(rec, [{0:1,1:.6,2:.4}[YEAR-int(x["연도"])] for x in rec])
def rate(car, rec, num_, den, k, base):
    """표본 k 만큼 base 를 섞은 비율. 통산과 최근을 반반"""
    f = lambda t: (num_(t) + base*k) / (den(t) + k) if t else base
    return .5*f(car) + .5*f(rec)

def bat_raw(r, legend):
    car, rec = blend(r, legend, "PA", lambda x: x["OBP"]+x["SLG"])
    g = lambda n, d, k, b: rate(car, rec, n, d, k, b)
    pa, ab = (lambda t: t["PA"]), (lambda t: t["AB"])
    onb = lambda t: t["H"]-t["HR"]-t["2B"]-t["3B"]+t["BB"]+t["HBP"]
    return {"파워": g(lambda t: t["TB"]-t["H"], ab, 150, .085) + 1.2*g(lambda t: t["HR"], pa, 150, .010),
            "정확": g(lambda t: t["H"], ab, 250, .238),
            "선구": g(lambda t: t["BB"], pa, 150, .075),
            "인내": -g(lambda t: t["SO"], pa, 150, .215),
            "주루": math.sqrt(max(0, g(lambda t: t["SB"]-.6*t["CS"], onb, 60, .035))) + 2.0*g(lambda t: t["3B"], ab, 300, .0035)}
def pit_raw(r, legend, slot):
    car, rec = blend(r, legend, "TBF", lambda x: x["SO"])
    g = lambda n, d, k, b: rate(car, rec, n, d, k, b)
    bf = lambda t: t["TBF"]
    def lob(t): return t["H"]+t["BB"]+t["HBP"]-t["R"]
    s = [x for x in seasons(r) if x["G"] > 0]; last = [x for x in s if int(x["연도"]) >= YEAR-2]
    ipg = add(last)["IP"]/add(last)["G"] if last else 1
    vol = sum(sorted((x["IP"] for x in last), reverse=True)[:2])/2 if last else 20
    return {"구위": g(lambda t: t["SO"], bf, 130, .160), "제구": -g(lambda t: t["BB"]+t["HBP"], bf, 130, .112),
            "안정": -g(lambda t: 9*t["ER"], lambda t: t["IP"], 40, 5.6)-1.6*g(lambda t: t["H"], bf, 200, .252)*4,
            "장타억제": -g(lambda t: t["HR"], bf, 300, .025),
            "위기": g(lob, lambda t: t["H"]+t["BB"]+t["HBP"]-1.4*t["HR"], 120, .655),
            "체력": .55*math.log(max(vol, 10)) + .16*ipg}

POSV = {"포수":6,"유격수":8,"중견수":6,"2루수":4,"3루수":3,"우익수":1,"좌익수":-3,"1루수":-4}
LG = {}
for p, (ip, e, po, a, sb, cs) in REC["leagueDefense"].items(): LG[p] = dict(rf=(po+a)/ip*9, ar=a/ip*9, er=e/(po+a+e), cs=cs/max(1, sb+cs))
def defense(r, pos, legend, name):
    aw = [a for a in r["awards"] if "수비상" in a[1]]
    if legend: return LEG_DEF[name]
    tot = w = 0
    for y, p, ip, e, po, a, sb, cs in r["defense"]:
        if p not in POSV or num(ip) <= 0: continue
        ip, e, po, a, sb, cs = map(num, (ip, e, po, a, sb, cs)); L = LG[p]; k = ip/(ip+350)
        rf = ((po+a)/ip*9/L["rf"]-1) if p not in ("포수", "1루수") else (a/ip*9/L["ar"]-1)*.35
        er = 1 - (e+L["er"]*60)/(po+a+e+60)/L["er"]
        z = clamp(rf*28, -6, 7)*k + clamp(er*5, -5, 5)*k
        if p == "포수": z += clamp((cs/max(1, sb+cs)-L["cs"])*45, -7, 7)*k
        wt = ip*{0:1,1:.7,2:.5,3:.35,4:.25}.get(YEAR-y, .2)
        tot += wt*(POSV[p]+z); w += wt
    base = 64 + tot/w if w else 52
    base += clamp(math.log(max(w, 1)/500)*2.6, -9, 5) if w else -2             # 많이 맡길수록 믿을 만한 수비
    return base + min(9, sum(4 if int(a[0]) >= YEAR-1 else 2.5 for a in aw))
LEG_DEF = {"박경수":88, "박용택":64, "박병호":78}                              # 수비 세부 기록이 없는 시절

ps = D["players"]; raw = {}
for p in ps:
    r = REC["players"].get(p["id"])
    if r: raw[p["id"]] = pit_raw(r, 0, p["slot"]) if p["pos"] == "투수" else bat_raw(r, p["slot"] == "레전드")
def scaler(keys, group):
    o = {}
    for k in keys:
        v = [raw[p["id"]][k] for p in group]; o[k] = (st.mean(v), st.pstdev(v))
    return o
bats = [p for p in ps if p["id"] in raw and p["pos"] != "투수" and p["slot"] != "레전드"]; pits = [p for p in ps if p["id"] in raw and p["pos"] == "투수"]
SB, SP = scaler(["파워","정확","선구","인내","주루"], bats), scaler(list(W_PIT), pits)
MID, STEP = 70, 10.5
for p in ps:
    pit = p["pos"] == "투수"; r = REC["players"].get(p["id"]); W = W_PIT if pit else W_BAT; p.pop("estimated", None)
    if not r: ab = dict(zip(W, EST[p["name"]])); p["estimated"] = True
    else:
        sc = SP if pit else SB; ab = {k: MID + STEP*(raw[p["id"]][k]-m)/s for k, (m, s) in sc.items()}
        aw = r["awards"]; old = p["slot"] == "레전드"
        big = sum(3 if a[1] == "KBO MVP" else 2 if "골든글러브" in a[1] else 1 if "신인상" in a[1] else 0 for a in aw)
        up = min(5, big*(.5 if old else .6))                                    # 활약: MVP·골든글러브·신인상
        for k in (("구위","안정") if pit else ("파워","정확")): ab[k] += up
        if not pit: ab["수비"] = defense(r, p["pos"], old, p["name"])
        elif any("수비상" in a[1] for a in aw): ab["위기"] += 2
    ab = {k: int(clamp(round(soft(ab[k], 85, .65)), 35, 99)) for k in W}
    w = dict(W)
    if not pit:
        d = {"포수":.27,"유격수":.27,"중견수":.24,"2루수":.22,"3루수":.19,"우익수":.14,"좌익수":.12,"1루수":.10}.get(p["pos"], .10)
        if p["slot"] == "지명타자": d = .04
        s = (1-d)/(1-w["수비"]); w = {k: (d if k == "수비" else v*s) for k, v in w.items()}
    elif p["slot"] in ("구원", "마무리"): s = (1-.03)/(1-w["체력"]); w = {k: (.03 if k == "체력" else v*s) for k, v in w.items()}
    avg = sum(ab[k]*w[k] for k in w)
    p["ab"] = ab; p["ovr"] = int(clamp(round(soft(74 + (avg-MID)*1.4, 90, .75)), 50, 99))
    p["grade"] = "신화" if p["slot"] == "레전드" else "전설" if p["name"] in ABROAD else "스타" if p["ovr"] >= STAR else "일반"
    if r:
        t = r["total"]; p["career"] = {k: t[k] for k in (("ERA","G","W","L","SV","HLD","IP","SO") if pit else ("AVG","G","H","HR","RBI","SB","OBP","SLG"))}
        c = {}
        for y, a in r["awards"]: c.setdefault(a.replace("KBO ", "").replace(" 부문", ""), []).append(y)
        if c: p["awards"] = [[k, sorted(v)] for k, v in c.items()]
        else: p.pop("awards", None)
head = {k: v for k, v in D.items() if k != "players"}
(R/"data/players.json").write_text("{\n" + "".join(f" {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},\n" for k, v in head.items()) + ' "players": [\n  ' + ",\n  ".join(json.dumps(p, ensure_ascii=False) for p in ps) + "\n ]\n}\n", encoding="utf-8")
if __name__ == "__main__":
    from collections import Counter
    print(Counter(p["grade"] for p in ps), "OVR 평균", round(st.mean(p["ovr"] for p in ps), 1))

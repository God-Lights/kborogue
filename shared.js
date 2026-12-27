"use strict";
// 도감(index.html)과 게임(game.html)이 함께 쓰는 데이터, 아이콘, 선수 카드
/* ======================= 데이터 ======================= */
const DATA = window.KBO_DATA;
const TEAMS = DATA.teams, CHART = DATA.chart, SKILLS = DATA.skills;
const GENERIC = SKILLS.filter(s => !s.owner); // 전용 스킬 제외 (일반 습득/자동 배정용)
const SK_BY_ID = Object.fromEntries(SKILLS.map(s => [s.id, s]));
const COLOR = {두산:"#1a1748",LG:"#c30452",SSG:"#ce0e2d",KIA:"#ea0029",삼성:"#074ca1",롯데:"#041e42",한화:"#f37321",NC:"#315288",KT:"#1a1a1d",키움:"#820024","무속성":"#556"};
const MAIN_PARK = {두산:"잠실",LG:"잠실",SSG:"인천 SSG랜더스필드",KIA:"광주 챔피언스필드",삼성:"대구 라이온즈파크",롯데:"사직",한화:"대전 볼파크",NC:"창원 NC파크",KT:"수원 KT위즈파크",키움:"고척 스카이돔"};
const SECOND_PARK = {롯데:"울산 문수",한화:"청주",삼성:"포항",KIA:"군산"};
const PARK_MOD = {두산:"big",LG:"big",키움:"dome",SSG:"small"};
const MOD_TXT = {big:"넓은 구장: 강타 위력 ↓", small:"좁은 구장: 강타 위력 ↑", dome:"돔: 필드효과 무효"};
const RARITY = { // 희귀도 규칙 — 여기만 고치면 됨
  common:{name:"일반",mult:1.0,w:70},
  star:{name:"스타",mult:1.1,w:20},
  legend:{name:"전설(해외진출)",mult:1.25,w:7},
  mythic:{name:"신화(은퇴 레전드)",mult:1.4,w:3},
};

/* ======================= 아이콘 (SVG) ======================= */
const ICON = {
  ball:'<circle cx="12" cy="12" r="9"/><path d="M6 5.5c3 3.5 3 9.500 0 13M18 5.500c-3 3.500-3 9.500 0 13"/>',
  doc:'<path d="M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6"/>',
  clip:'<path d="M5 5h14v16H5zM9 3h6v4H9zM9 12h6M9 16h6"/>',
  seal:'<path d="M4 3h16v12H4zM8 7h8M8 11h4"/><circle cx="16" cy="15" r="3"/><path d="M14.500 18v4l1.500-1 1.500 1v-4"/>',
  globe:'<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3.500 3 3.500 15 0 18M12 3c-3.500 3-3.500 15 0 18"/>',
  medal:'<circle cx="12" cy="15" r="6"/><path d="M9 9.500 6 3M15 9.500 18 3M12 12.500v5"/>',
  star:'<path fill="currentColor" d="m12 3 2.700 5.800 6.300.8-4.600 4.300 1.200 6.300L12 17.100 6.400 20.200l1.200-6.300L3 9.600l6.300-.8z"/>',
  refresh:'<path d="M20 11a8 8 0 1 0-2.300 6.300M20 5v6h-6"/>',
  cart:'<path d="M3 4h3l2.500 11h9L20 8H7"/><circle cx="9.500" cy="19" r="1.500"/><circle cx="16.500" cy="19" r="1.500"/>',
  play:'<path fill="currentColor" d="M7 4v16l13-8z"/>',
  flame:'<path d="M12 3c1 4 6 6 6 11a6 6 0 0 1-12 0c0-2 1-3.500 2-4.500 0 2 1 3 2 3 1-3-1-5 2-9.500z"/>',
  swirl:'<path d="M12 12a2 2 0 1 1 2 2 4 4 0 1 1-4-4 6 6 0 1 1 6 6"/>',
  shield:'<path d="M12 3 5 6v6c0 4.500 3 7.500 7 9 4-1.500 7-4.500 7-9V6z"/>',
  trophy:'<path d="M7 4h10v6a5 5 0 0 1-10 0zM7 6H4c0 3 1 5 3 5M17 6h3c0 3-1 5-3 5M12 15v4M8 20h8"/>',
  out:'<circle cx="12" cy="12" r="9"/><path d="m8 8 8 8M16 8l-8 8"/>',
  heal:'<path d="M9 4h6v5h5v6h-5v5H9v-5H4V9h5z"/>',
  train:'<path d="M3 9v6M6 6v12M18 6v12M21 9v6M6 12h12"/>',
};
const ic = n => `<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">${ICON[n]}</svg>`;

/* ======================= 유틸 ======================= */
const $app = document.getElementById("app");
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const num = v => { const n = parseFloat(v); return Number.isFinite(n) ? n : null; };
const clamp = (x,a,b) => Math.max(a, Math.min(b, x));
const rnd = (a,b) => a + Math.random()*(b-a);
const ri = (a,b) => Math.floor(rnd(a, b+1));
const pick = arr => arr[Math.floor(Math.random()*arr.length)];
const shuffle = a => { a = a.slice(); for (let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]];} return a; };
const sleep = ms => new Promise(r => setTimeout(r, ms));
function hash(s){ let h=2166136261; for (const c of String(s)) { h^=c.charCodeAt(0); h=Math.imul(h,16777619); } return h>>>0; }
const teamOf = name => name ? (TEAMS.find(t => String(name).toUpperCase().includes(t)) || null) : null;
const stageMult = n => n >= 0 ? (2+n)/2 : 2/(2-n);
const LOGO = {키움:"kiwoom.png",삼성:"samsung.png",KT:"kt.png",KIA:"kia.png",두산:"doosan.png",SSG:"ssg.png",NC:"nc.png",한화:"hanwha.png",LG:"lg.svg",롯데:"lotte.svg"}; // assets/teams/
const logo = (t,alt="") => LOGO[t] ? `<img class="logo" src="assets/teams/${LOGO[t]}" alt="${alt}">` : "";
const badge = t => `<span class="badge" style="background:${COLOR[t]||COLOR["무속성"]}">${esc(t||"무속성")}</span>`;
const typesOf = f => [f.type, f.type2].filter(Boolean);
const defMult = (atkType, f) => atkType ? typesOf(f).reduce((m,t)=>m*typeMult(atkType,t),1) : 1; // 이중 타입은 배율 곱
const badges = f => typesOf(f).length ? typesOf(f).map(badge).join(" ") : badge(null);
const typeMult = (atkType, defType) => (atkType && defType && CHART[atkType]) ? CHART[atkType][defType] ?? 1 : 1;

/* ======================= 선수 → 파이터 ======================= */
const posGroup = pos => !pos ? "지명타자" : pos.includes("투") ? "선발" : pos.includes("포") ? "포수" : pos.includes("내") ? "내야" : pos.includes("외") ? "외야" : "지명타자";
const canUse = (sk, f) => sk.position==="전체" || sk.position===f.pg || (sk.position==="지명타자" && f.pg!=="선발");

function toFighter(p){
  const pg = posGroup(p.pos), type = teamOf(p.team), rar = RARITY[p.rarity] ? p.rarity : "common";
  const f = {id:String(p.id), name:p.name||"무명", team:p.team||"무소속", type, pos:p.pos||"", pg,
    type2:teamOf(p.type2), role:p.role||"active", photo:p.photo||"", photoPos:p.photoPos||null, number:p.number, desc:p.desc||"", rarity:rar,
    atk:p.atk??60, def:p.def??60, spd:p.spd??60, mnt:p.mnt??60, hp:p.hp??150};
  f.skills = Array.isArray(p.skills) && p.skills.length
    ? (p.skills.length>=4 ? [] : [BASIC(f)]).concat(p.skills.map(id=>SK_BY_ID[id]).filter(Boolean).map(s=>({...s,cur:s.pp})))
    : starterSkills(f);
  return f;
}
const BASIC = f => ({id:"basic", name: f.pg==="선발" ? "기본 투구" : "기본 타격", team:"", category: f.pg==="선발"?"투구":"타격", power:42, pp:null, effect:"무속성 기본기", position:"전체"});
function starterSkills(f){
  const pool = GENERIC.filter(s => typesOf(f).includes(s.team) && canUse(s,f));
  const dmg = shuffle(pool.filter(s => s.power>0)), sup = shuffle(pool.filter(s => s.power===0));
  const chosen = [];
  if (dmg.length) chosen.push(dmg.pop());
  const rest = shuffle([...dmg, ...sup]);
  while (chosen.length < 3 && rest.length) chosen.push(rest.pop());
  return [BASIC(f), ...chosen].map(s => ({...s, cur:s.pp}));
}

/* ======================= 선수 카드 ======================= */
const RSHORT = {common:"일반",star:"스타",legend:"전설",mythic:"신화"};
const OVR_BONUS = {common:0,star:2,legend:4,mythic:6};
const ovrOf = f => Math.round((f.atk*2+f.def+f.spd+f.mnt)/5 + (f.hp-150)/10 + (OVR_BONUS[f.rarity]||0));
const stv = v => `<b${v>=90?' class="hi"':""}>${v}</b>`;
// 컴프야 스타일 선수 카드. u 를 주면 레벨/HP 바 표시
function fighterCard(f, extra="", cls="", u=null){
  const tc = COLOR[f.type]||"#445", types = typesOf(f);
  const role = f.role==="foreign" ? `<em class="role">${ic("globe")} 용병</em>` : f.role==="legend" ? `<em class="role">${ic("medal")} 레전드</em>` : "";
  const hpP = u ? u.hp/u.max*100 : 0;
  return `<div class="pc r-${f.rarity} ${cls}" ${extra} title="${esc(f.desc||"")}" style="--tc:${tc}">
   <div class="pc-in">
    ${f.photo ? `<img class="pc-ph" src="${esc(f.photo)}"${f.photoPos?` style="object-position:${+f.photoPos.x}% 10%;top:${+f.photoPos.y}%"`:""} alt="" referrerpolicy="no-referrer" onerror="this.style.display='none'">` : `<div class="pc-ph empty">${ic("ball")}</div>`}
    <div class="pc-shine"></div>
    <div class="pc-top">
      <div class="ovr"><b>${ovrOf(f)}</b><span>${esc(f.pos||"?")}</span></div>
      <div class="pc-tags"><em class="rar rar-${f.rarity}">${RSHORT[f.rarity]}</em>${role}</div>
    </div>
    <div class="pc-bot">
      <div class="nm"><b>${esc(f.name)}</b>${f.number!=null?`<span>#${esc(f.number)}</span>`:""}<span class="logos">${types.map(t=>logo(t,t)).join("")}</span>${u?`<span class="lv">Lv${u.lv||1}</span>`:""}</div>
      ${u?`<div class="bar" style="height:6px"><i class="${hpP<25?"low":hpP<55?"mid":""}" style="width:${hpP}%"></i></div><div class="hpt">HP ${u.hp}/${u.max}</div>`:""}
      <div class="st"><div>HP${stv(f.hp)}</div><div>타격${stv(f.atk)}</div><div>수비${stv(f.def)}</div><div>주력${stv(f.spd)}</div><div>멘탈${stv(f.mnt)}</div></div>
      <div class="sks">${(u?u.sk:f.skills).filter(s=>s.id!=="basic").map(s=>(s.signature?ic("star"):"")+esc(s.name)).join(" · ")||"기본기"}</div>
    </div>
   </div></div>`;
}

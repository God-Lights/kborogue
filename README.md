# 크보로그
KBO 선수 로그라이크 배틀 (팀=타입, 구장=바이옴).

- 실행: `index.html` 을 브라우저로 열기 (외부 API 없음)
- 데이터: `data/types.json`(상성), `data/skills.json`(스킬), `data/players.json`(선수)
  - 수정 후 `python3 tools/build_data.py` → `game-data.js` 재생성
  - `data/players.json` 선수 필드: `id,name,team,pos,number,rarity,hp,atk,def,spd,mnt` (+ 선택: `photo`, `skills:[스킬id…]`)
  - 현재 선수는 `tools/gen_seed_players.py` 가 만든 가상 시드 (10팀×8명)

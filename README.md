# 크보로그
KBO 선수 로그라이크 배틀 (팀=타입, 구장=바이옴).

- 실행: `index.html` 을 브라우저로 열기 (외부 API 없음)
- 데이터: `data/types.json`(상성), `data/skills.json`(스킬), `data/players.json`(선수)
  - 수정 후 `python3 tools/build_data.py` → `game-data.js` 재생성
  - `data/players.json` 선수 필드: `id,name,team,pos,number,rarity,hp,atk,def,spd,mnt` (+ 선택: `photo`, `skills:[스킬id…]`)
  - 현재 선수 명단은 비어 있음 (드래프트에 최소 8명 필요)
- 전용기: `skills.json` 스킬에 `owner:"선수이름"`, `signature:true` → 해당 선수 전용, 전투 UI에 별 아이콘 표시, 보상 교체 대상 제외. 선수의 `skills`에 id로 지정.
- 이중 타입: 선수에 `type2`(팀 이름) 지정 → 방어 시 상성 배율 곱, 두 팀 스킬 모두 +25% 보너스.
- 임시 선수 규칙: 팀당 현역 3 + 현역 용병 1(`role:"foreign"`) + 레전드/신화 1(`role:"legend"`, `rarity:"legend"|"mythic"`). 전설=해외진출, 신화=팀 은퇴 레전드.
- 사진 위치 조정: 얼굴이 배지에 가리면 `photoPos:{"x":가로 0~100,"y":아래로 내릴 %}` 지정.

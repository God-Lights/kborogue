# 크보로그
KBO 선수 도감. 팀이 타입이고 선수마다 스탯과 전용기가 있다.

- `index.html`: 도감 (선수, 스킬, 상성). 브라우저로 열면 된다.
- `game.html`: 로그라이크 배틀 프로토타입 (보류 중, 도감에서 링크하지 않음)
- `shared.js`, `shared.css`: 둘이 함께 쓰는 데이터 처리, 아이콘, 선수 카드
- 데이터: `data/types.json`(상성), `data/skills.json`(스킬), `data/players.json`(선수)
  - 수정 후 `python3 tools/build_data.py` → `game-data.js` 재생성
  - `data/players.json` 선수 필드: `id,name,team,pos,number,rarity,hp,atk,def,spd,mnt` (+ 선택: `photo`, `skills:[스킬id…]`)
  - 도감 번호는 `players.json` 순서대로 매겨지므로 새 선수는 맨 뒤에 추가
- 전용기: `skills.json` 스킬에 `owner:"선수이름"`, `signature:true` → 해당 선수 전용, 전투 UI에 별 아이콘 표시, 보상 교체 대상 제외. 선수의 `skills`에 id로 지정.
- 이중 타입: 선수에 `type2`(팀 이름) 지정 → 방어 시 상성 배율 곱, 두 팀 스킬 모두 +25% 보너스.
- 임시 선수 규칙: 팀당 현역 3 + 현역 용병 1(`role:"foreign"`) + 레전드/신화 1(`role:"legend"`, `rarity:"legend"|"mythic"`). 전설=해외진출, 신화=팀 은퇴 레전드.
- 사진 위치 조정: 얼굴이 배지에 가리면 `photoPos:{"x":가로 0~100,"y":아래로 내릴 %}` 지정.
- 구단 심볼: `assets/teams/` 에 이미지를 넣고 `shared.js`의 `LOGO`에 팀 이름과 파일명을 추가.
- `data/squads.json`: 2027 시즌 팀별 24명 스쿼드 후보(선발 5, 구원 4, 마무리 1, 주전 8, 지명타자 1, 후보 5). 2026-12-27까지의 이적을 반영했고, 기록은 2026 정규시즌 공식 기록. 이적 선수는 `from`·`move`, KBO 첫 시즌 선수는 `kboRookie`(기록 없음), 미계약 FA는 `unsignedFA`에 표시. 아직 도감에는 연결하지 않음.

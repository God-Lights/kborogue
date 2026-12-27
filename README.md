# 크보로그
2027 시즌 KBO 선수 도감. 나머지 게임 요소는 나중에 하나씩 추가할 예정.

- `index.html`: 도감. 브라우저로 열면 된다.
- `data/players.json`: 팀당 스쿼드 24명(선발 5, 구원 4, 마무리 1, 주전 8, 지명타자 1, 후보 5)과 팀 레전드. 수정 후 `python3 tools/build_data.py` → `dex-data.js` 재생성
  - 필드: `id,name,team,slot,pos,stat` (+ 선택: `type2, number, photo, photoPos, desc, foreign, from, move, kboRookie`)
  - `stat`은 2026 정규시즌 공식 기록. `from`·`move`는 2026-27 스토브리그 이적, `kboRookie`는 KBO 첫 시즌이라 기록 없음
  - 레전드는 `slot:"레전드"`로 스쿼드 24명과 따로 둔다. 미계약 FA는 `unsignedFA`에 표시
- 능력치, OVR, 등급: `data/records.json`(KBO 통산, 연도별, 최근 5년 수비, 수상)으로 `python3 tools/rate.py`가 계산해 `players.json`에 넣는다. 그다음 `build_data.py` 실행
  - 타자: 파워, 정확, 선구, 인내, 주루, 수비 / 투수: 구위, 제구, 안정, 장타억제, 위기, 체력
  - 통산 50% + 최근 3년 50%, 출장이 적으면 낮게 보정, MVP·골든글러브·신인상·수비상 가산. OVR은 여섯 능력치의 포지션별 가중 평균
  - 등급: 신화=팀 레전드, 전설=해외에 진출했던 선수, 스타=OVR 81 이상, 나머지는 일반
  - KBO 첫 시즌 선수는 `rate.py`의 `EST`에 직접 정한 추정치(`estimated`), 레전드 수비는 `LEG_DEF`에 직접 지정
- `type2`: 심볼을 하나 더 가진 선수(예: 박해민 LG + 삼성). 두 팀 화면에 모두 나온다.
- 사진: `assets/players/`에 넣고 `photo`에 경로 지정. 없으면 팀 심볼로 표시. 얼굴이 가리면 `photoPos:{"x":가로 0~100,"y":아래로 내릴 %}`
- 구단 심볼: `assets/teams/`

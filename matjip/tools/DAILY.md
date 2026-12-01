# 매일 자동 반영 절차 (맛집 글 생성 작업이 끝난 뒤)

1. 하루 폴더(블로그부업-매일업데이트/<실행일>/)를 저장소 밖 임시 폴더에 내려받는다. 각 식당 폴더에 `NN_식당명_블로그본문.html`, `NN_식당명_이미지.html` 이 있어야 한다.
2. `cd matjip/tools && python3 import_post.py <하루 폴더> --drop-unconfirmed`
   - data.js 항목과 img/<id>/ 이미지(thumb, hero, menu)가 만들어진다. 가격을 모르는 메뉴는 `가격 정보 없음` 으로 둔다. 사이트에 `확인 필요` 문구가 없어야 한다.
   - 새로 생긴 id 는 `git diff matjip/data.js` 로 확인한다. 같은 식당(이름+주소)은 자동으로 건너뛴다.
3. 번역(en, ja, vi, id): 번역 폴더에 `dish.txt` 와 `r1.txt` 를 만든다.
   - dish.txt: 새 메뉴 이름마다 한 줄 `한글|en|ja|vi|id` (이미 data_i18n.js 에 있는 이름은 생략). 가격 문자열은 필요 없다(숫자+원은 자동 변환).
   - r1.txt: 식당마다 `=== <id>` 줄 다음에 `키|en|ja|vi|id` 줄. 키: name, program, episode, title, pill, heroText, note, menuWhat, aroundNote(있을 때), i1 i2 …(intro), t1h t1b t2h t2b …(tips 제목/본문), h1 h2 …(hist), a1n a1d a2n a2d …(around 이름/설명), ih io it ip(info hours/off/tel/park, 한국어 값이 있는 것만). 줄바꿈은 글자 그대로 `\n`.
   - 표기 규칙: 식당 이름은 en/vi/id `Romanized (한글)`, ja 는 가타카나+(한글). 지역 pill 은 `Seoul · Mapo-gu · Hongdae` / `ソウル・麻浦区・弘大`. 주소·출처 제목은 한국어 그대로 둔다. vi/id 가격은 `27.000 won`, ja 는 ウォン, en 은 KRW. 번역에 한글을 남기지 않는다(괄호 안 상호 제외).
   - 각 줄은 `|` 로 정확히 5칸이어야 한다: `awk -F'|' '!/^===/ && NF!=5' r1.txt`
   - `python3 tools/merge_tr.py <번역 폴더>` 로 data_i18n.js 에 합친다.
4. 프로그램 필터: app.js 의 PROGS 에 새 프로그램이 없으면 5개 언어 이름과 함께 한 줄 추가한다(없으면 원문 이름으로 표시됨).
5. 고정 페이지 다시 만들기: `python3 tools/build_pages.py` (matjip 폴더에서). 번역을 합치고 필터를 고친 뒤에 실행해야 새 맛집의 영어 페이지가 생긴다. 출력의 한국어·영어 개수가 같은지 확인한다. (2번의 자동 실행은 번역 전이라 이 단계를 대신하지 않는다.)
6. 테스트: `python3 -m http.server` 후 Playwright 로 index.html, r.html?id=<새 id> 를 ko/en/ja/vi/id 로 열어(localStorage 'matjip.lang') JS 오류, 가로 넘침, '확인 필요' 문구가 없는지 본다.
7. 커밋 후 main 에 push. 새로 생긴 `ko/`, `en/` 페이지와 `pages.js`, `sitemap.xml`, `index.html` 도 함께 커밋한다.

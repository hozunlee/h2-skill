# 검색어 조사

도구는 agweb(사용자 기본 브라우저 도구). 작업마다 고유 workspace를 쓰고 끝나면 `close`.

## 1. 키워드플래너 (검색량, 연관 키워드)

```sh
agweb -w <슬러그>-kw open -p ${AGWEB_PROFILE} "https://ads.naver.com/manage/ad-accounts/${NAVER_AD_ACCOUNT_ID}/sa/tool/keyword-planner"
agweb -w <슬러그>-kw snapshot | grep -E 'textbox|조회하기'   # 로그인 화면이면 아래 ask
agweb -w <슬러그>-kw show && agweb -w <슬러그>-kw ask "네이버 로그인 후 키워드 플래너 화면이 뜨면 Done" --url="https://ads.naver.com/manage" --timeout=600000
```

- `ask --url`은 반드시 `https://ads.naver.com/manage`처럼 앞부분부터. `keyword-planner`만 주면 로그인 주소의 redirect 파라미터에 걸려 로그인 전에 끝난다. ask는 백그라운드로 돌리고 끝 알림을 기다린다.
- 프로필 `${AGWEB_PROFILE}`는 로그인이 남아 있으면 바로 열린다(블로그 에디터도 같은 프로필).
- 입력: `textbox "한줄에 하나씩 입력하세요. (최대 5개까지)"`에 띄어쓰기 없는 키워드 5개를 줄바꿈으로(`fill <ref> $'a\nb\nc'`) → `조회하기`.
- 넣을 5개: 모델명(`스노우맨8`), 브랜드+시리즈(`일광전구스노우맨`), 브랜드(`일광전구`), 일반어(`무드등`), 상황어(`집들이선물`).
- 결과 표는 화면에 보이는 줄만 읽힌다. `전체 다운로드`로 엑셀을 받는다(연관 1,000개 안팎).

```sh
agweb -w <슬러그>-kw download 'role=button[name="전체 다운로드"]' --filename=<슬러그>-keywordplanner.xlsx --download-dir=${BLOG_DIR}/buying/raw
python3 -I ~/.agents/skills/buylog/scripts/kw_xlsx.py planner ${BLOG_DIR}/buying/raw/<슬러그>-keywordplanner.xlsx '<관련 정규식>' 45
```

- download가 `--download-dir`를 무시하고 현재 폴더에 떨어질 때가 있다. Events의 `downloaded <경로>`를 보고 `raw/`로 옮긴다.

## 2. 데이터랩 (추세, 시즌)

로그인 필요 없음. 주소 `https://datalab.naver.com/keyword/trendSearch.naver`, 기간 기본값 1년.

- 주제어 1~5: `textbox "주제어N"`에 이름, 바로 아래 `textbox "주제어 N에 해당하는 ..."`에 변형을 쉼표로.
- 비교할 5개: 메인(변형 3~4개 묶음) + 서브 후보 4개. 검색량이 아주 큰 상황어(집들이선물)는 넣으면 나머지가 납작해지니 빼고, 키워드플래너 숫자로 판단한다.
- 조회 버튼은 접근성 트리에 없다: `agweb click "a._trend_search_detail_query"`.
- 결과 페이지 `다운로드` → `raw/<슬러그>-datalab.xlsx` → `kw_xlsx.py datalab <파일>`로 월 평균 표.

## 3. 정하는 법

- 메인: 상품을 콕 집는 검색어 중 검색량이 가장 큰 것 + 브랜드명(테스트: `일광전구 스노우맨8` = 일광전구스노우맨 2,750 + 스노우맨8 950 + 일광전구 18,640을 한 덩어리로).
- 서브: 검색량 큰 상황어 1개(집들이선물 49,900) + 데이터랩에서 오르는 일반어 1개(무선무드등, 11월부터 약 4배) + 상품 성격 일반어 2개(테이블조명, 미니무드등).
- 너무 넓은 일반어(무드등 33,550)는 태그로만.
- 상품명·모델명 검색어가 월 1,000 미만이면 첫 보고 때부터 일반어 메인 후보(`<공간>+<품목>`, 예: 거실 장스탠드 = 장스탠드 8,850 + 거실스탠드조명 7,750)를 같이 낸다. 경쟁 "중간"인 쪽을 먼저 권하고, 상품명은 제목에서 메인 바로 뒤에 둔다(유로 플로어 램프 글에서 사용자가 다시 요청했다).
- 데이터랩에서 메인이 지금 오르는 철인지 한 줄로 적는다(예: 스노우맨은 12월이 1년 중 최고).
- 결과는 research 파일 2~4절에 표로: 키워드 / PC / 모바일 / 합 / 경쟁 / 쓰임, 월별 추세, 결정.

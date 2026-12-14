# 네이버 블로그 에디터 (agweb)

프로필 `${AGWEB_PROFILE}`, workspace `<슬러그>-write`. 사용자가 같은 창에서 직접 고치기도 하니, 사용자가 끝났다고 하기 전에는 `close`하지 않는다.

```sh
A() { agweb -w <슬러그>-write "$@"; }
```

## 1. 새 글 열기

```sh
A open -p ${AGWEB_PROFILE} "https://blog.naver.com/${NAVER_BLOG_ID}/postwrite" && A wait --load
A screenshot --filename=<scratchpad>/w1.png   # 보고 판단
```

- "작성 중인 글이 있습니다" 창이 뜨면 아무것도 누르지 않는다. 확인은 그 글을 열고, 취소는 그 자동저장본을 버릴 수 있다. `A show && A ask "작성 중이던 글을 정리하고 빈 새 글 화면에서 Done" --timeout=600000`(백그라운드)로 넘기고, 끝나면 스크린샷으로 빈 화면인지 확인한다.
- 로그인 화면이면 `ask`로 로그인을 넘긴다.

## 2. 제목·본문 입력 (③ 임시저장)

```sh
A click "text=제목" && A type --instant "<제목>"
A click "text=글감과 함께 나의 일상을 기록해보세요!"
# body.txt = 원고에서 제목 줄과 해시태그 줄을 뺀 본문, ** 와 줄 앞 "> " 제거
bash <스킬 폴더>/scripts/type_body.sh <슬러그>-write body.txt   # 백그라운드로
```

- `type_body.sh`: 시작 전과 실패할 때마다 `agweb show`로 창을 띄우고, 한 줄이 재시도까지 실패하면 Enter를 누르지 않고 멈춘다. 끝나면 에디터 본문을 body.txt와 비교한다. 출력 `SAME N lines`(종료 0) / `DIFF …`(1) / `STOP line i/N`(2).
- 왜: agweb 창이 최소화되면 페이지가 멈춰 `type`이 줄마다 실패하는데 `press Enter`는 먹어서 빈 줄만 쌓였다(프리하이커 128줄, 유로 램프 106줄 중 16줄).
- `STOP`이면 창을 띄운 채 그 줄부터 남은 줄만 다시 넣는다. 이미 망가졌으면 본문 문단을 클릭 → `Meta+a` → `Backspace`로 본문만 비우고(제목은 남는다) 다시 넣는다.
- 한 번에 `type`하면 줄바꿈이 사라진다. 스크립트로 만든 paste 이벤트는 에디터가 무시한다. 한 줄씩 `type` + `Enter`가 된다(130줄 약 3~4분). 도는 동안 사용자에게 에디터 창을 최소화하거나 건드리지 말라고 말한다.
- zsh: `>`가 noclobber로 막히면 `>|`. `set -- $VAR`는 단어로 안 나뉘니 배열 `(…)`을 쓴다.
- 저장: `A click 'role=button[name="저장"] >> nth=0'`. 첫 저장은 `RabbitTempPostWrite`, 이후는 `RabbitTempPostUpdate`(`A requests --filter=TempPost`로 200 확인). 첫 저장 뒤 `임시저장된 글 보기, N개`가 1 늘어난다.
- 쿠팡 URL 줄은 Enter 뒤 링크 카드가 자동으로 붙는다.

## 3. 사진 (④)

준비(사진 폴더 `buying/<YYMMDD>-<상품명>/`가 있으면):
- 사진을 `sips -Z 420`으로 줄여 보고, 원고의 `【사진: …】` 자리에 하나씩 맞춘다. 사진마다 캡션 초안(보이는 것만).
- 사용자는 사진이 많은 쪽을 좋아한다. 자리에 안 맞는 사진도 버리지 말고 어울리는 섹션에 자리를 더 만든다(원고에도 `【사진】` 줄 추가).
- 주문 캡처는 개인정보를 보고 올린다. 주문번호 등은 `ffmpeg -vf "drawbox=x=..:y=..:w=..:h=..:color=0xEEEEEE:t=fill"`로 가린 사본만 올린다(PIL·ImageMagick 없음).
- alt에는 업로드한 파일 이름이 그대로 들어간다(대체 텍스트 칸이 없다). 원본은 두고 `upload/`에 글 순서 번호 + 키워드 이름 사본(`01-아디다스-테렉스-프리하이커SL-고어텍스-박스.jpg`)을 만든다.

넣기: 스킬이 직접 올린다(테스트 2회차부터). 자리표시 줄을 잡고 올리면 사진이 그 줄 바로 아래에 들어간다. 한 번에 한 장씩.

```sh
U=<upload 폴더>
mark() { A --raw eval "(()=>{document.querySelectorAll('[data-ag]').forEach(e=>e.removeAttribute('data-ag')); const p=[...document.querySelectorAll('.se-component.se-text .se-text-paragraph')].find(p=>p.innerText.replace(/​/g,'').trim()==='$1'); if(!p) return 'none'; p.setAttribute('data-ag','1'); p.scrollIntoView({block:'center'}); return 'ok'})()"; }
up()  { [ "$(mark "$1")" = ok ] && A click '[data-ag="1"]' >/dev/null && A press End >/dev/null \
        && A upload 'button.se-image-toolbar-button' "$U/$2" >/dev/null && echo "ok $2" || echo "FAIL $2"; sleep 3; }
del() { [ "$(mark "$1")" = ok ] && A click '[data-ag="1"]' >/dev/null && A press Meta+ArrowRight >/dev/null \
        && A press Meta+Shift+ArrowLeft >/dev/null && A press Backspace >/dev/null && A press Backspace >/dev/null; }
up "【사진: 박스 위 프리하이커 SL】" 01-….jpg     # 전부 올린 뒤
del "【사진: 박스 위 프리하이커 SL】"              # 자리표시 줄 지우기(앞 빈 줄 하나만 남음)
```

- `mark`는 본문 문단에만 `data-ag` 표시를 단다. `text="…"` 클릭은 같은 글자의 캡션을 잡을 수 있고, `css >> text=` 조합은 agweb에서 invalid selector다.
- 첫 사진에 `대표`가 붙는다.
- 구성 확인:
  `A --raw eval "JSON.stringify([...document.querySelectorAll('.se-components-wrap > .se-component')].map((c,i)=>[i,[...c.classList].find(x=>/^se-(image|imageStrip|imageGroup|video)/.test(x))||'', c.querySelector('img')?.alt||'', (c.innerText||'').replace(/​/g,'').trim().slice(0,30)]))"`
- 사진 확인용 스크린샷은 앞부분에 몰아서 찍는다. 중간부터 `screenshot`이 `WKErrorDomain Code=1`로 계속 실패한 적이 있다.

## 4. 캡션

캡션 칸은 사진을 선택해야 나타난다(선택 전에는 크기 0).

```sh
cap() { n=$(( $1 + 1 )); B=".se-components-wrap > .se-component:nth-child($n)"
  A --raw eval "document.querySelector('$B img').scrollIntoView({block:'center'})" >/dev/null
  A click "$B img" >/dev/null; A wait 500 >/dev/null
  A click "$B .se-caption .se-text-paragraph" >/dev/null && A type --instant "$2" >/dev/null && echo "ok $1" || echo "FAIL $1"; }
cap 2 "일광전구 스노우맨8 포터블 딥 네이비"
```

- 세로로 긴 사진은 가운데로 스크롤하지 않으면 선택이 안 잡힌다.
- 캡션은 사진에 보이는 것만(박스 표기 등). 메인 검색어는 몇 개에만. 내용을 못 본 사진은 놓인 섹션 이름 정도로.
- 브랜드 공식 사진은 캡션 끝에 `(출처: <브랜드> 공식몰)`.
- 사진이 선택된 채로 innerText를 읽으면 떠 있는 툴바 글자가 섞인다. 확인은 `.se-caption .se-text-paragraph`로.
- 동영상 설명 칸은 사용자가 쓴다.
- 끝나고 캡션 글자가 본문 문단에 새지 않았는지 확인한다.

## 5. 꾸미기 (⑤)

줄 고르기: JS Range로 고르면 에디터가 무시하고 커서 위치 글자에 서식이 걸린다(사고 나면 `A press Meta+z`). 키보드로 고른다(한 줄짜리 문단만).

```sh
# mark()는 3절
sel()  { [ "$(mark "$1")" = ok ] && A click '[data-ag="1"]' >/dev/null && A press Meta+ArrowRight >/dev/null && A press Meta+Shift+ArrowLeft >/dev/null; }
bold() { sel "$1" && A click "button.se-bold-toolbar-button" >/dev/null; }
bg()   { sel "$1" && A click "button.se-background-color-toolbar-button" >/dev/null && A click ".se-color-palette[data-color=\"$2\"]" >/dev/null; }
head2(){ sel "$1" && A click "button.se-text-format-toolbar-button" >/dev/null && A click 'role=button[name="소제목"]' >/dev/null; }
```

인용구: 줄을 고르고 인용구를 누르면 고른 글자는 사라지고 빈 인용구(`내용을 입력하세요.`)가 생긴다. 안에 다시 쳐 넣는다.

```sh
quoteize() { first="$1"; cnt=$2; style=$3; shift 3      # style: default(따옴표) | quotation_line(세로줄) | …bubble/underline/postit/corner
  mark "$first" >/dev/null; A click '[data-ag="1"]' >/dev/null; A press Home >/dev/null
  for j in $(seq 1 $((cnt-1))); do A press Shift+ArrowDown >/dev/null; done; A press Shift+End >/dev/null
  A click 'button.se-text-icon-toolbar-select-option-button[data-name="quotation"]' >/dev/null; sleep 0.5
  A click "button[data-name=quotation][data-value=$style]" >/dev/null; sleep 1
  A --raw eval "(()=>{document.querySelectorAll('[data-ag]').forEach(e=>e.removeAttribute('data-ag')); const q=[...document.querySelectorAll('.se-components-wrap > .se-quotation')].find(c=>c.innerText.includes('내용을 입력하세요')); q.querySelector('.se-quote .se-text-paragraph').setAttribute('data-ag','1'); q.scrollIntoView({block:'center'}); return 'ok'})()" >/dev/null
  A click '[data-ag="1"]' >/dev/null; local f=1
  for l in "$@"; do [ $f = 1 ] || A press Enter >/dev/null; f=0; A type --instant "$l" >/dev/null; done; }
quoteize "평소 255" 2 default "평소 255" "아디다스 테렉스 프리하이커 SL 255"
```

- `출처 입력` 칸은 비워 둔다(발행본에 안 보인다).
- 목록을 인용구에 넣을 때는 줄 앞 `* `를 뺀다.

적용 기준(2회차 발행본, 사용자가 더 꾸미길 원함):
- 쿠팡 고지: `bold` + `bg "#fff8b2"`
- 섹션 머리(뭐냐면 / 써 보니 / 쓰는 법 / 고른 이유 / 카테고리 파일의 섹션): `head2`
- 인용구 2~3개: 사이즈·핵심 숫자 같은 짧은 정보는 `default`, `[제품 스펙]`·비교 스펙 목록은 `quotation_line`
- `[제품 스펙]`, 모델명 줄, 가격 줄, 결론 1줄, 끝 `짱` 줄: `bold`
- 형광펜 `bg "#fff8b2"` 5줄 안팎: 대표 경험·결론 문장(섹션마다 1줄쯤)
- 적용 후 확인: 문단 innerHTML에서 `<b>`, `background-color`, `.se-sectionTitle`, `.se-quotation`을 찾아 목록으로 보여 준다. 연달아 걸면 `bold`가 빠진 적이 있으니(2줄), 빠진 줄은 다시 건다.

## 6. 해시태그

본문 맨 끝 빈 문단에 원고의 해시태그 줄을 입력한다.

```sh
A click ".se-components-wrap > .se-component:last-child .se-text-paragraph" && A press Meta+ArrowDown && A type --instant "<해시태그 줄>" && A press Space
```

- 본문 해시태그가 발행 창 태그 칸에 자동으로 들어가는지는 확인 못 했다. 발행 때 사용자가 확인한다.

## 7. 저장하고 넘기기

- `저장` → `RabbitTempPostUpdate` 200 확인 → 스크린샷을 `buying/raw/<슬러그>-*.png`로.
- 발행 창(`발행` 버튼)은 열지 않는다. 카테고리 `샀습니다.`와 발행은 사용자가 한다.

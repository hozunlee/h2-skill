# 네이버 블로그 에디터 (블로그 모드 ③~⑤)

조작 방법은 buylog와 같은 에디터·같은 계정이라 `${SKILLS_DIR}/buylog/references/editor.md`를 그대로 따른다(새 글 열기, 한 줄씩 입력, 저장 확인, `mark`/`up`/`del`/`cap`/`sel`/`bold`/`head2`/`quoteize`, 도구 함정). 이 파일은 travelogue에서 다른 점만 적는다.

- 프로필 `${AGWEB_PROFILE}`, workspace `travelogue-day<N>[-part<k>]-write`.
- 입력 전에 `A show`. 창이 최소화되면 `type`이 줄마다 실패한다(buylog 3회차).
- 사용자가 같은 창에서 직접 고치기도 하니, 끝났다고 하기 전에는 `close`하지 않는다.

## 1. 원고 → body.txt

원고는 줄 사이에 빈 줄을 두고, 에디터 빈 문단은 폭 없는 공백(U+200B) 한 글자 줄로 적는다. 입력용으로 바꾼다.

```sh
python3 - <원고> body.txt <<'EOF'
import sys
src, out = sys.argv[1], sys.argv[2]
lines = open(src, encoding='utf-8').read().split('\n')
# 첫 머리(제목 후보·메모)가 있으면 본문 시작 줄(`독일 · 오스트리아 · 체코`)부터 자른다
start = next(i for i, l in enumerate(lines) if l.startswith('독일 · 오스트리아 · 체코'))
body = []
for l in lines[start:]:
    if l == '':
        continue                     # md 문단 구분용 빈 줄은 버린다
    body.append('' if l.strip('​') == '' else l)   # U+200B 줄 = 에디터 빈 문단
# 마지막 해시태그 줄은 6절에서 따로 넣는다
if body and body[-1].startswith('#'):
    body.pop()
open(out, 'w', encoding='utf-8').write('\n'.join(body) + '\n')
EOF
```

입력은 buylog `editor.md` 2절 루프로 하되, 제목·루프를 스크립트 파일로 만들어 백그라운드로 돌린다(208줄 약 5분). JS는 작은따옴표 변수에 담아 `eval "$JS"`로 넘긴다. `"$(...)"` 안에 `\$`와 `>|`를 섞으면 zsh 파싱 오류가 난다.

입력이 끝나면 반드시 대조한다. 실패한 줄은 재시도도 실패하는 경우가 있는데(1일차 ② 208줄 중 3줄), Enter는 먹어서 그 자리가 빈 문단으로 남고 줄 수는 맞다. `cmp body.txt editor.txt`가 다르면 어긋난 줄 번호의 문단(0부터 세면 번호-1)에 다시 넣는다.

```sh
fix() { r=$(A --raw eval "(()=>{document.querySelectorAll('[data-ag]').forEach(e=>e.removeAttribute('data-ag'));const p=[...document.querySelectorAll('.se-component.se-text .se-text-paragraph')][$1];if(!p||p.innerText.replace(/​/g,'').trim()!=='')return 'notempty';p.setAttribute('data-ag','1');p.scrollIntoView({block:'center'});return 'ok'})()")
  [ "$r" = ok ] && A click '[data-ag="1"]' >/dev/null && A type --instant "$2" >/dev/null && echo "ok $1" || echo "FAIL $1 $r"; }
fix 108 "【사진: 펍 앞 거리】"     # body.txt 109번째 줄
```

다시 `cmp`해서 같으면 저장한다. 저장 확인은 `A requests --filter=TempPost`에서 `RabbitTempPostWrite`(첫 저장) 200과 저장 개수 +1.

`【사진`, `【장소 카드`, `【링크` 줄은 그대로 입력한다. 사진은 3절에서 그 줄에 올리고 지운다. 장소 카드와 링크는 사용자가 채운다.

## 2. 꾸미기 기준 (1일차 ① 발행본에서 읽음)

| 대상 | 서식 |
|---|---|
| 머리말 `독일 · 오스트리아 · 체코` + 기간 줄 | 인용구 `default` |
| `오늘 요약` 블록(요약 줄 + 쓴 돈 줄) | 인용구 `quotation_postit` |
| `○○ 알아두기` 박스 | 인용구 `quotation_line` |
| 질문형 귀띔 블록(`그 유명한 / ○○가 위험하진 않은가?`) | 인용구 `default` |
| 섹션 머리(`장소명 : 한 마디`, 상황 한 줄) | `head2` 소제목 |
| `< ... >` 꺾쇠 귀띔 | 그대로 둔다 |

- 1편은 본문 대부분에 배경색 서식이 걸려 있었다. 형광펜 기준으로 읽기 어려워 형광펜은 쓰지 않는다. 사용자가 원하면 한 섹션에 한 줄까지.
- 굵게는 소제목에 딸려 오는 것 말고는 쓰지 않는다.
- 1편은 가로 사진 묶음(`se-imageStrip`)을 11번 썼다. 스킬은 아직 묶음을 만들지 못한다. 한 장씩 올리고, 묶음은 사용자가 에디터에서 한다(방법을 찾으면 여기 적는다).
- 1편의 캡션은 1개뿐이었다. 캡션은 사용자가 원할 때만 단다.

## 3. 사진

사진 폴더: `${BLOG_DIR}/europe/day<N>/` (사용자가 넣는다). 없으면 사진 단계를 건너뛰고 `【사진` 줄을 남긴다.

- 찍은 시각으로 원문 순서에 맞춘다: `mdls -raw -name kMDItemContentCreationDate <파일>`. HEIC는 `sips -s format jpeg`로 사본을 만든다.
- 보기용은 `sips -Z 420`. 자리에 안 맞는 사진도 버리지 말고 어울리는 섹션에 `【사진】` 자리를 더 만든다(사용자는 사진이 많은 쪽을 좋아한다).
- 업로드 사본은 `upload/`에 글 순서 번호 + 검색어 이름으로(`01-프랑크푸르트-트램-마인강.jpg`). alt에 파일 이름이 들어간다.
- 사람 얼굴이 크게 나온 다른 사람, 예약 화면·티켓의 이름과 번호는 올리기 전에 사용자에게 묻는다. 가릴 때는 ffmpeg `drawbox` 사본만 올린다.

## 4. 장소 카드·링크

- 장소 카드(`se-placesMap`)를 넣는 조작은 아직 확인하지 않았다. 사용자가 넣는다.
- 이전 편 링크는 `m.blog.naver.com/PostSearchList.naver?blogId=${NAVER_BLOG_ID}&searchText=<제목 일부>`로 주소를 찾아 보고에 적는다. 넣는 건 사용자.

## 5. 하지 않는 것

buylog `SKILL.md` 5장과 같다. 발행 창을 열지 않고, "작성 중인 글이 있습니다" 창은 `agweb ask`로 넘기고, 이미 발행된 글은 고치지 않는다. 카테고리와 발행은 사용자가 한다.

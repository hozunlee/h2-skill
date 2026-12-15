# h2-skill

네이버 블로그 글을 쓰는 [Claude Code](https://claude.com/claude-code) 스킬 모음입니다. 사용자의 메모와 사진으로 초안을 쓰고, 사용자 문체를 지키고, 네이버 에디터에 넣어 임시저장까지 합니다. 발행은 사람이 합니다.

| 스킬 | 하는 일 | 부르는 말 |
|---|---|---|
| [`buylog`](buylog/SKILL.md) | 「샀습니다.」 구매 후기. 검색어 조사(키워드플래너·데이터랩) → 정보 소싱 → 초안 → 에디터 입력 → 사진·캡션·꾸미기 → 임시저장 | `/buylog`, `<상품명> 샀습니다 블로그` |
| [`techlog`](techlog/SKILL.md) | 「써 봤습니다.」 기술 체험기. 조사(퍼플렉시티·공식 확인) → 검색어(출시 직후 1개월 일간) → 체험 칸 비운 초안 → 질문으로 체험 메모 → 비교·채점 → 이미지 렌더 → 에디터 임시저장 | `/techlog`, `<서비스명> 써 봤다 블로그` |
| [`travelogue`](travelogue/SKILL.md) | 여행기. 블로그(일차별), 브런치(장면 에세이), 카페(도시별 엮기) 세 모드 | `/travelogue`, `블로그 N일차`, `브런치 뼈대`, `카페 <도시>` |
| [`_shared`](_shared/ko-patterns.md) | 한국어 AI 문장 패턴 목록. 두 스킬이 humanizer와 함께 쓴다 | (직접 부르지 않음) |

## 원칙

- 사실을 지어내지 않습니다. 경험 문장은 사용자 메모·답변에 있는 것만, 정보 문장은 출처 URL이 있는 것만 씁니다. 모르는 칸은 `【 】`로 남기고 질문으로 돌립니다.
- 사용자 문체를 따릅니다. 샘플 글이 규칙보다 우선합니다.
- 발행 버튼, 비밀번호 입력, 로그인은 하지 않습니다. 로그인은 사용자에게 넘깁니다.
- 쿠팡 파트너스 링크가 있으면 공정위 지침대로 본문 첫 줄에 고지 문구를 넣습니다.

## 필요한 것

- Claude Code
- agweb 브라우저 CLI(macOS `Agweb.app`, 0.4.0에서 확인): 네이버 에디터·키워드플래너·데이터랩 조작. 네이버 로그인이 저장된 프로필 하나
- humanizer 스킬(`~/.agents/skills/humanizer/`): AI 문장 패턴 제거
- (buylog) 네이버 광고 계정(키워드플래너), 퍼플렉시티 MCP(`perplexity-web`), 쿠팡 파트너스 링크(선택)
- `python3`(표준 라이브러리만), `ffmpeg`(사진 대조표·가리기)

## 설치

```bash
git clone https://github.com/hozunlee/h2-skill.git ~/h2-skill
```

```bash
for s in buylog techlog travelogue; do ln -s ~/h2-skill/$s ~/.claude/skills/$s; done
```

```bash
mkdir -p ~/.agents/skills && ln -s ~/h2-skill/_shared ~/.agents/skills/_shared
```

## 설정

개인 값은 문서에 `${이름}`으로 적혀 있고, 실제 값은 저장소 루트의 `.env`에서 읽습니다. `.env`는 git에 올라가지 않습니다.

```bash
cp ~/h2-skill/.env.example ~/h2-skill/.env
```

| 변수 | 뜻 |
|---|---|
| `BLOG_DIR` | 글·사진·조사 파일을 두는 폴더. buylog는 `buying/`, techlog는 `tech/`, travelogue는 `europe/` 아래를 쓴다 |
| `SKILLS_DIR` | 이 저장소 경로 |
| `MAPCY_DOCS_DIR` | travelogue 원문·초안 폴더 |
| `NAVER_BLOG_ID` | `blog.naver.com/<여기>` |
| `NAVER_AD_ACCOUNT_ID` | 키워드플래너 주소의 광고 계정 번호 |
| `AGWEB_PROFILE` | 네이버 로그인이 저장된 agweb 프로필 이름 |
| `SPOUSE_NICKNAME`, `COMPANION` | 글에서 쓰는 동행 호칭 |

travelogue는 여행 고정 사실(기간, 루트, 동행)을 `travelogue/references/trip.md`에서 읽습니다. 이것도 개인 정보라 git에 없습니다. `trip.example.md`를 복사해 채웁니다.

문체 샘플은 `${BLOG_DIR}/buying/samples/`(buylog)에 본인 글 몇 편을 마크다운으로 넣어 둡니다.

## 폴더

```
buylog/
  SKILL.md                 흐름, 사실 규칙, 산출물, 하지 않는 것
  references/
    keywords.md            키워드플래너·데이터랩, 메인·서브 검색어 정하는 법
    research.md            퍼플렉시티 + 공식 페이지 확인, research 파일 구성
    voice.md format.md     문체, 원고 틀
    checklist.md           셸로 세는 점검표
    coupang.md             쿠팡 파트너스 링크·고지 문구
    editor.md              네이버 에디터 조작(입력, 사진, 캡션, 꾸미기, 저장)
    category-*.md          상품 종류별 차이(신발, 인테리어)
  scripts/
    kw_xlsx.py             키워드플래너·데이터랩 엑셀을 표로
    type_body.sh           에디터 본문 입력(창 최소화 감지, 실패하면 멈춤, 원고와 비교)
techlog/
  SKILL.md                 흐름, 사실 규칙, 산출물 (에디터·문체·스크립트는 buylog를 같이 씀)
  references/
    research.md keywords.md 조사, 검색어(1개월 일간)
    format.md              문체 차이, 원고 틀, 체험 질문
    compare.md             같은 질문 비교, 후킹·채점
    images.md              공식 이미지 수집, HTML 렌더
    editor-extra.md        에디터 보충, 발행글 고치기
    checklist.md
  assets/                  thumb.html collage.html
  scripts/datalab_daily.py 데이터랩 일간 표
travelogue/
  SKILL.md
  references/              blog.md brunch.md cafe.md voice.md checklist.md editor.md trip.example.md
_shared/ko-patterns.md
```

## 라이선스

[MIT](LICENSE)

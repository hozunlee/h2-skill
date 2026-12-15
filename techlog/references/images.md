# 사진: 모으기와 만들기

## 1. 공식 이미지 모으기 (②, 서브에이전트)

서브에이전트 하나에 맡긴다. 지시에 넣을 것:
- 받을 곳: 서비스 공식 누리집, 회사 뉴스룸·보도자료, 정부 보도자료. 블로그·커뮤니티 이미지는 받지 않는다.
- 저장: `${BLOG_DIR}/tech/<YYMMDD>-<한글명>/NN-<설명>.<확장자>`(번호 01부터).
- `_photos.md`: 파일 / 무엇 / 출처 URL / 이용조건(공공누리 유형, "ALL RIGHTS RESERVED" 등) / 쓸 수 있나.
- 파일 수정 금지, 받은 파일 실행 금지.

받은 뒤:
- `_photos.md`의 이용조건을 보고 쓸 수 없는 것을 표시한다(테스트: 정책브리핑 카드는 공공누리 예외).
- 사용자에게 결합·창작해서 써도 되는지 묻고, 답을 `_photos.md` 끝 "사용 결정"에 적는다.
- 회사 뉴스룸 사진을 그대로 쓰면 캡션 끝에 `(출처: <회사> 뉴스룸)`.

## 2. HTML 렌더로 만들기 (⑤)

틀: `${SKILLS_DIR}/techlog/assets/thumb.html`(1080×1080 대표 이미지), `assets/collage.html`(같은 질문 비교 콜라주, 비교가 있을 때만). 콜라주 칸 수는 대상 수에 맞춰 `<div class=c>` 줄을 더하거나 지우고, 2~4개면 `grid-template-columns`를 `repeat(<대상 수>,1fr)`로, 5개 이상이면 3열로 둔다. 대표 이미지의 로고 칸도 서비스 수에 맞춘다. 캡처는 3절에서 가린 사본을 쓴다.

```sh
W=<scratchpad>/img; mkdir -p $W
cp ${SKILLS_DIR}/techlog/assets/thumb.html ${SKILLS_DIR}/techlog/assets/collage.html $W/
cp "<사진 폴더>/01-ci.png" $W/ci.png      # 영문 이름으로 복사, html에서는 상대 경로
# html의 {{…}} 자리를 채운다
agweb -w <슬러그>-img open "file://$W/thumb.html" && agweb -w <슬러그>-img resize 1080 1080 && agweb -w <슬러그>-img screenshot --filename=$W/thumb.png
agweb -w <슬러그>-img goto "file://$W/collage.html" && agweb -w <슬러그>-img resize 1800 1200 && agweb -w <슬러그>-img screenshot --full-page --filename=$W/collage.png
agweb -w <슬러그>-img close
```

- 한글 경로의 이미지는 `file://`에서 안 뜬다. scratchpad에 영문 이름으로 복사한다.
- 렌더 결과는 Read로 열어 눈으로 확인한다.
- 여러 장 복사 루프는 `bash -c`로 돌린다(zsh 배열은 1부터).
- 셸 `rm`이 `-i` 별칭이면 멈춘다. 지울 때는 `/bin/rm -f`로 내가 만든 파일만.

## 3. 캡처 개인정보 (④ 시작 전, 모든 캡처)

사용자 캡처를 하나씩 열어 아래가 보이는지 본다. 하나라도 있으면 가린 사본을 만들고, 원본은 콜라주·업로드에 쓰지 않는다.

- 계정 이름, 프로필 사진, 전화번호, 이메일
- 상단 알림 막대(메시지 미리보기, 다른 앱 알림)
- 대화 목록·사이드바의 다른 대화 제목, 이전 질문
- 위치, 주소, 결제·구독 정보

```sh
# 좌표는 원본 픽셀 기준. 여러 곳이면 drawbox를 쉼표로 잇는다
ffmpeg -i in.jpeg -vf "drawbox=x=0:y=0:w=1080:h=120:color=0xEEEEEE:t=fill" -q:v 2 in-masked.jpeg
```

- 가린 사본은 Read로 열어 확인한다. 가렸는지 애매하면 사용자에게 묻는다.
- 가린 곳을 `_photos.md`에 파일별로 한 줄 적는다.

## 4. upload 사본

`<사진 폴더>/upload/`에 글 순서 번호 + 키워드 이름으로 복사한다(`01-모두의AI-써봤습니다.png`, `09-리만가설-6개AI-비교.png`). alt에 파일 이름이 들어간다. 원본은 두고 사본만 올린다. 캡처는 3절을 거친 사본(가릴 것이 없었으면 원본 사본)만 넣는다.

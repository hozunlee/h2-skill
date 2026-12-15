# 에디터 보충 (buylog editor.md에 더해)

기본 조작은 `../../buylog/references/editor.md`. 워크스페이스는 `<슬러그>-write`, 프로필 `${AGWEB_PROFILE}`. 아래는 tech 글에서 새로 겪은 것.

## 1. 로그인

프로필 로그인이 풀려 있을 수 있다. 에디터가 로그인 화면이면 `A show && A ask "네이버 로그인 후 Done" --url=https://blog.naver.com --timeout=600000`(백그라운드).

## 2. 본문·제목 다시 넣기

- 본문만 비우기: 본문 문단 클릭 → `Meta+a` → `Backspace`(제목은 남는다). 그 뒤 `type_body.sh`로 다시 넣는다. 사진도 다시 올려야 하니 사진 넣기 전에만 쓴다.
- 제목만 바꾸기: `A click '.se-documentTitle .se-text-paragraph' && A press Meta+a && A type --instant "<제목>"`.

## 3. 캡션

캡션 칸이 화면 밖이면 클릭이 실패한다. 사진을 고른 뒤 `.se-caption`을 `scrollIntoView` 하고 누른다.

## 4. 해시태그 위치

마지막 블록이 소제목 뒤 텍스트 한 덩어리면 buylog 6절 방식(`last-child` + `Meta+ArrowDown`)이 블록 맨 앞에 넣었다. 마지막 줄(`(M.D에 써 봄.)`)을 `mark`로 잡고 `Meta+ArrowRight` → `Enter` 두 번 → `type`.

## 5. 줄 고치기·끼워 넣기

헬퍼(인용구 안 문단까지 찾는다):

```sh
m2() { A --raw eval "(()=>{document.querySelectorAll('[data-ag]').forEach(e=>e.removeAttribute('data-ag')); const p=[...document.querySelectorAll('.se-components-wrap .se-text-paragraph')].filter(p=>!p.closest('.se-caption')).find(p=>p.innerText.replace(/​/g,'').trim()===\`$1\`); if(!p) return 'none'; p.setAttribute('data-ag','1'); p.scrollIntoView({block:'center'}); return 'ok'})()"; }
endof() { [ "$(m2 "$1")" = ok ] && A click '[data-ag="1"]' >/dev/null && A press Meta+ArrowRight >/dev/null; }
repl() { endof "$1" && A press Meta+Shift+ArrowLeft >/dev/null && A type --instant "$2" >/dev/null; }   # 한 줄 문단만
tl() { local f=1; for l in "$@"; do [ $f = 1 ] || A press Enter >/dev/null; f=0; [ -n "$l" ] && A type --instant "$l" >/dev/null; done; }
```

- 먼저 대상 문단 높이로 한 줄인지 본다(`getBoundingClientRect().height`가 줄 높이 하나, 27px 안팎). 두 줄로 접힌 문단은 `Meta+Shift+ArrowLeft`가 화면 한 줄만 고른다. 지울 때는 첫 글자 좌표에 `mousedown/mouseup` → `Home` → `Shift+ArrowRight` 글자 수만큼.
- 줄을 바꿔 치면 원래 줄의 굵게·형광펜을 물려받고, 거기서 `Enter`로 만든 다음 줄도 물려받는다. 끝나고 서식을 다시 확인한다.
- 굵은 줄(대상 이름 등) 앞에 새 문단을 넣을 때는 그 앞의 빈 문단을 잡아 거기서 친다. 굵은 줄에서 `Home` 후 치면 굵게가 묻는다.
- 문단 끝에서 빈 줄(`""`)을 연달아 넣으면 커서가 다음 소제목으로 넘어가 소제목이 덮어써진 적이 있다(테스트: 후킹 넣다가 `모두의 AI가 뭐냐면`이 사라짐). 소제목 바로 앞 문단에 끼워 넣은 뒤에는 소제목 목록을 다시 확인한다.
- 자리표시 줄(`QQ1`)을 먼저 쳐 두고 buylog `quoteize "QQ1" 1 <style> <줄들…>`로 인용구를 만든다. 인용구 안 줄이 빠지는 일이 있으니 끝나고 인용구 글자를 읽어 대조하고, 빠진 줄은 `endof <앞 줄>` → `Enter` → `type`.

## 6. 발행된 글 고치기 (사용자가 직접 요청했을 때만)

1. 발행본을 먼저 읽는다: `A goto "https://blog.naver.com/PostView.naver?blogId=${NAVER_BLOG_ID}&logNo=<번호>"` 후 `iframe#mainFrame` 안 `.se-main-container .se-component` 글자를 뽑는다. 사용자가 발행하며 고친 것(제목, 문장 추가, 링크 카드)을 찾아 원고 md에 먼저 반영한다. 사용자 수정은 되돌리지 않는다.
2. 수정 화면: `A goto "https://blog.naver.com/PostUpdateForm.naver?blogId=${NAVER_BLOG_ID}&logNo=<번호>"`.
3. 5절 헬퍼로 바뀐 줄만 고친다. 본문 전체를 다시 넣지 않는다(사진·캡션이 날아간다).
4. 대조: 에디터 문단 글자(캡션·제목·`출처 입력` 제외, 빈 줄 제외)와 원고(제목·사진 자리·빈 줄 제외)를 `rtk proxy diff`. 남는 차이는 `* ` 목록 표시뿐이어야 한다.
5. 여기서 멈추고 사용자에게 바뀐 줄 목록과 대조 결과를 보여 주며 "발행해"를 받는다. 처음 요청에 발행까지 들어 있었어도 이 확인은 한다.
6. 답을 받으면 `발행` → 발행 창을 스크린샷으로 보고 카테고리·공개 설정은 건드리지 않는다 → 창 안 `발행`(`A find "발행"`의 두 번째 버튼). `RabbitUpdate.naver` 200과 `PostView` 이동을 확인한다.
7. 발행본을 다시 읽어 새 섹션과 사진 수를 확인한다.

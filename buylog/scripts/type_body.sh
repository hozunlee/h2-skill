#!/usr/bin/env bash
# 네이버 에디터 본문에 body.txt를 한 줄씩 넣는다.
# 사용: type_body.sh <agweb workspace> <body.txt>
# - 시작 전과 실패할 때마다 agweb show (창이 최소화되면 type이 실패한다)
# - 한 줄이 재시도까지 실패하면 Enter를 누르지 않고 바로 멈춘다(빈 줄이 쌓이지 않게)
# - 끝나면 에디터 본문을 body.txt와 비교한다
# 종료 코드: 0 같음, 1 내용 다름, 2 입력 실패로 멈춤
set -u
W="$1"; BODY="$2"
A() { agweb -w "$W" "$@"; }
LAST='.se-components-wrap .se-component.se-text .se-text-paragraph >> nth=-1'

A show >/dev/null 2>&1
total=$(awk 'END{print NR}' "$BODY"); i=0   # 끝 줄바꿈이 없어도 마지막 줄을 센다
while IFS= read -r line || [ -n "$line" ]; do
  i=$((i+1))
  if [ -n "$line" ] && ! A type --instant "$line" >/dev/null 2>&1; then
    A show >/dev/null 2>&1
    A click "$LAST" >/dev/null 2>&1; A press End >/dev/null 2>&1
    if ! A type --instant "$line" >/dev/null 2>&1; then
      echo "STOP line $i/$total: $line"
      echo "창을 띄운 채로, 마지막 문단 끝에서 ${i}번째 줄부터 다시 넣는다." >&2
      exit 2
    fi
  fi
  if [ "$i" -lt "$total" ] && ! A press Enter >/dev/null 2>&1; then
    A show >/dev/null 2>&1
    if ! A press Enter >/dev/null 2>&1; then
      echo "STOP enter $i/$total: $line"
      echo "창을 띄운 채로, 마지막 문단 끝에서 Enter 후 $((i+1))번째 줄부터 다시 넣는다." >&2
      exit 2
    fi
  fi
done < "$BODY"

OUT=$(mktemp)
A --raw eval '[...document.querySelectorAll(".se-component.se-text .se-text-paragraph")].map(p=>p.innerText.replace(/​/g,"").replace(/\n$/,"")).join("\n")' > "$OUT" 2>/dev/null
EXP=$(mktemp); cat "$BODY" > "$EXP"; [ -n "$(tail -c1 "$BODY")" ] && echo >> "$EXP"   # 끝 줄바꿈 없는 원고도 비교되게
if cmp -s "$EXP" "$OUT"; then echo "SAME $i lines"; rm -f "$OUT" "$EXP"; exit 0; fi
echo "DIFF (본문 $(wc -l < "$EXP")줄 / 에디터 $(wc -l < "$OUT")줄)"; diff "$EXP" "$OUT" | head -20
rm -f "$OUT" "$EXP"; exit 1

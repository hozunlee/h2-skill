#!/usr/bin/env python3
"""데이터랩 엑셀을 일간 표로 읽는다(출시 직후 1개월 추세용). 외부 패키지 없이 zip/XML로 파싱.

셀 주소(r="C5")로 열 위치를 맞추므로 빈 셀이 있어도 열이 밀리지 않는다.
값이 없는 날은 '-'로 표시하고 평균에서 뺀다.

사용:
  python3 -I datalab_daily.py <파일.xlsx>
"""
import re, sys, zipfile
import xml.etree.ElementTree as ET

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'


def col(ref):
    n = 0
    for ch in re.match(r'[A-Z]+', ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


def rows(path):
    z = zipfile.ZipFile(path)
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si'):
            ss.append(''.join(t.text or '' for t in si.iter(NS + 't')))
    sheet = sorted(n for n in z.namelist() if n.startswith('xl/worksheets/sheet'))[0]
    out = []
    for row in ET.fromstring(z.read(sheet)).iter(NS + 'row'):
        r = {}
        for i, c in enumerate(row.findall(NS + 'c')):
            k = col(c.get('r')) if c.get('r') else i
            t = c.get('t'); v = c.find(NS + 'v')
            if t == 'inlineStr':
                r[k] = ''.join(x.text or '' for x in c.iter(NS + 't'))
            elif v is None:
                r[k] = None
            elif t == 's':
                r[k] = ss[int(v.text)]
            else:
                r[k] = v.text
        out.append(r)
    return out


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main(path):
    rs = rows(path)
    hi = next(i for i, r in enumerate(rs) if r.get(0) == '날짜')
    width = max(rs[hi]) + 1
    names = [rs[hi].get(i) or f'열{i}' for i in range(1, width, 2)]
    print('| 날짜 | ' + ' | '.join(names) + ' |')
    print('|---|' + '---|' * len(names))
    got = [[] for _ in names]
    for r in rs[hi + 1:]:
        d = r.get(0) or ''
        if not re.match(r'\d{4}-\d{2}-\d{2}', d):
            continue
        cells = []
        for k in range(len(names)):
            v = num(r.get(1 + 2 * k))
            if v is not None:
                got[k].append(v)
            cells.append('-' if v is None else f'{v:.2f}')
        print(f'| {d} | ' + ' | '.join(cells) + ' |')
    print('| 평균 | ' + ' | '.join(f'{sum(g) / len(g):.2f}' if g else '-' for g in got) + ' |')


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])

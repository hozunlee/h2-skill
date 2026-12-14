#!/usr/bin/env python3
"""네이버 키워드플래너·데이터랩 엑셀을 표로 읽는다. 외부 패키지 없이 zip/XML로 파싱.

사용:
  python3 -I kw_xlsx.py planner <파일.xlsx> [정규식] [개수]   # 연관키워드 월간검색수(PC+모바일) 내림차순
  python3 -I kw_xlsx.py datalab <파일.xlsx>                   # 일간 값을 월 평균으로
"""
import re, sys, zipfile, collections
import xml.etree.ElementTree as ET

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'

def rows(path):
    z = zipfile.ZipFile(path)
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).iter(NS + 'si'):
            ss.append(''.join(t.text or '' for t in si.iter(NS + 't')))
    sheet = sorted(n for n in z.namelist() if n.startswith('xl/worksheets/sheet'))[0]
    out = []
    for row in ET.fromstring(z.read(sheet)).iter(NS + 'row'):
        r = []
        for c in row.findall(NS + 'c'):
            t = c.get('t'); v = c.find(NS + 'v')
            if t == 'inlineStr':
                r.append(''.join(x.text or '' for x in c.iter(NS + 't')))
            elif v is None:
                r.append('')
            elif t == 's':
                r.append(ss[int(v.text)])
            else:
                r.append(v.text)
        out.append(r)
    return out

def num(v):
    v = str(v).replace(',', '').strip()
    if v.startswith('<'):
        return 5  # "< 10"은 5로 본다
    try:
        return int(float(v or 0))
    except ValueError:
        return 0

def planner(path, pattern=None, limit=40):
    rs = rows(path)
    body = [r for r in rs[1:] if r and r[0]]
    if pattern:
        body = [r for r in body if re.search(pattern, r[0])]
    body.sort(key=lambda r: -(num(r[1]) + num(r[2])))
    print('| 키워드 | PC | 모바일 | 합 | 경쟁 |')
    print('|---|---|---|---|---|')
    for r in body[:int(limit)]:
        comp = r[7] if len(r) > 7 else ''
        print(f'| {r[0]} | {r[1]} | {r[2]} | {num(r[1]) + num(r[2]):,} | {comp} |')

def datalab(path):
    rs = rows(path)
    hi = next(i for i, r in enumerate(rs) if r and r[0] == '날짜')
    names = [rs[hi][i] for i in range(1, len(rs[hi]), 2)]
    agg = collections.OrderedDict()
    for r in rs[hi + 1:]:
        if not r or not re.match(r'\d{4}-\d{2}', r[0] or ''):
            continue
        m = agg.setdefault(r[0][:7], [[] for _ in names])
        for k in range(len(names)):
            try:
                m[k].append(float(r[1 + 2 * k]))
            except (IndexError, ValueError):
                pass
    for r in rs[:hi]:
        if r and r[0] == '기간':
            print('기간:', r[1])
    print('| 월 | ' + ' | '.join(names) + ' |')
    print('|---|' + '---|' * len(names))
    for m, v in agg.items():
        print(f'| {m} | ' + ' | '.join(f'{sum(x) / len(x):.1f}' if x else '-' for x in v) + ' |')

if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] not in ('planner', 'datalab'):
        print(__doc__); sys.exit(1)
    if sys.argv[1] == 'planner':
        planner(sys.argv[2], *(sys.argv[3:5]))
    else:
        datalab(sys.argv[2])

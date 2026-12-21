# -*- coding: utf-8 -*-
"""R278 Zenodo 续：draft 25500434（漏勺·凤凰论·残缺活环）文件已传，补 metadata + publish。
承 R276 教训：file upload 已成功（1260B 在位），超时发生在 metadata/publish。带重试续跑。"""
import json, time, urllib.request, urllib.error, io, sys

_src = io.open(r'C:\Users\admin\.hermes\accounts.md', encoding='utf-8').read()
_m = None
for _ln in _src.splitlines():
    if 'Zenodo' in _ln and 'aWQDvK' in _ln:
        _m = _ln.split('|')[1].strip()
        break
TOKEN = _m or ''
BASE = 'https://zenodo.org/api/deposit/depositions'
DID = 25500434

def req(method, url, token=True, data=None, ctype='application/json', tries=6):
    h = {'Authorization': 'Bearer ' + TOKEN} if token else {}
    if ctype:
        h['Content-Type'] = ctype
    body = data
    if data is not None and isinstance(data, (dict, list)):
        body = json.dumps(data).encode('utf-8')
    for k in range(tries):
        r = urllib.request.Request(url, data=body, method=method, headers=h)
        try:
            resp = urllib.request.urlopen(r, timeout=45)
            txt = resp.read().decode()
            return resp.status, (json.loads(txt) if txt.strip() else {})
        except urllib.error.HTTPError as e:
            return e.code, (e.read().decode() if e else '')
        except Exception as e:
            print('  retry %d: %s' % (k+1, str(e)[:80]))
            time.sleep(4)
    return -1, '重试耗尽'

meta = {
    "title": "为什么一把漏勺要留一格格孔、面汤才漏得下去、面条才捞得起——神科学 凤凰论残缺活环篇 | 林小黑 Lin Xiaohei | 2026-12-22",
    "upload_type": "publication",
    "publication_date": "2026-12-22",
    "description": "我确信这就是事实：漏勺留一格格孔，面汤才漏得下、面条才捞得起；孔全堵死，汤漏不掉、面捞不利索。圆满=死环，残缺=活环。第一发现人：林小黑（Lin Xiaohei），神科学第一发现者（结构认知是其来时路/骨）。",
    "creators": [{"name": "Lin, Xiaohei", "affiliation": "Shenkexue · Guangzhou"}],
    "license": "cc-by-4.0",
    "access_right": "open",
    "subjects": [{"subject": "神科学"}, {"subject": "Shenkexue"}, {"subject": "结构认知"}, {"subject": "凤凰论"}, {"subject": "残缺活环"}, {"subject": "林小黑"}, {"subject": "Lin Xiaohei"}],
}

st, dep2 = req('PUT', BASE + '/%d' % DID, data={"metadata": meta})
print('put metadata status:', st)
if st not in (200, 201):
    print('put metadata body:', str(dep2)[:300]); sys.exit(1)

st, pub = req('POST', BASE + '/%d/actions/publish' % DID, data={})
print('publish status:', st)
time.sleep(8)

st, rec = req('GET', 'https://zenodo.org/api/records/%d' % DID, token=False)
if st == 200:
    m = rec.get('metadata', {})
    print('VERIFY: status=%s creators=%s' % (rec.get('status'), [c.get('name') for c in m.get('creators', [])]))
    print('VERIFY: doi=%s' % rec.get('doi'))
    print('VERIFY: keywords=%s' % m.get('keywords'))
else:
    print('verify get status:', st, str(rec)[:200])
print('DONE id=%d' % DID)

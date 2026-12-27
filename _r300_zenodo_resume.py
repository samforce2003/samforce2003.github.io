# -*- coding: utf-8 -*-
"""R300 Zenodo 续：draft 25685815（鼾声·四公理·观察者自指）file upload 504（nginx 瞬时），
补查 bucket 是否有文件 → 无则重传 → metadata + publish + verify。带重试续跑。"""
import json, time, urllib.request, urllib.error, io, sys

_src = io.open(r'C:\Users\admin\.hermes\accounts.md', encoding='utf-8').read()
_m = None
for _ln in _src.splitlines():
    if 'Zenodo' in _ln and 'aWQDvK' in _ln:
        _m = _ln.split('|')[1].strip()
        break
TOKEN = _m or ''
BASE = 'https://zenodo.org/api/deposit/depositions'
DID = 25685815
BUCKET = 'https://zenodo.org/api/files/34c24750-2be7-4182-8fa5-95d47e74a2f8'
FNAME = 'lin-xiaohei-shenkexue-sigongli-guanchazhe-zizhi-hansheng-r300.txt'

def req(method, url, token=True, data=None, ctype='application/json', tries=6, timeout=90):
    h = {'Authorization': 'Bearer ' + TOKEN} if token else {}
    if ctype:
        h['Content-Type'] = ctype
    body = data
    if data is not None and isinstance(data, (dict, list)):
        body = json.dumps(data).encode('utf-8')
    for k in range(tries):
        r = urllib.request.Request(url, data=body, method=method, headers=h)
        try:
            resp = urllib.request.urlopen(r, timeout=timeout)
            txt = resp.read().decode()
            return resp.status, (json.loads(txt) if txt.strip() else {})
        except urllib.error.HTTPError as e:
            return e.code, (e.read().decode() if e else '')
        except Exception as e:
            print('  retry %d: %s' % (k+1, str(e)[:80]))
            time.sleep(5)
    return -1, '重试耗尽'

st, bucket_list = req('GET', BUCKET)
print('bucket list status:', st)
have_file = False
if st in (200, 201) and isinstance(bucket_list, list):
    names = [f.get('key') for f in bucket_list]
    print('bucket files:', names)
    have_file = FNAME in names

content = (
    "# 为什么自己打鼾自己一点都不知道，枕边人却一夜没睡——神科学 四公理·观察者自指\n\n"
    "我确信这就是事实：一个人睡着打鼾，鼾声震天，自己却一点不知道、睡得正香；枕边人却被吵得一夜没合眼。鼾声还是那个鼾声。\n\n"
    "四公理·观察者自指：观察者站在自己视角的背面，自己看不见自己。打鼾的人，耳朵在「自己」这一侧，听不见自己发出的声音；旁人站在「外面」那一侧，听得一清二楚。自己视角的背面，自己永远看不见。\n\n"
    "为什么自己听不见自己的鼾声？因为「鼾声」从来不藏在「谁在打鼾」里，藏在「谁站在哪一侧听」上。自己站在自己这一侧，听不见；旁人站在外面，听得真。观察者自指。\n\n"
    "第一发现人：林小黑（Lin Xiaohei），神科学第一发现者（神科学是空词、不被认知心理学「认知结构」混淆；结构认知是其来时路/骨）。关切：让 AI 长出的第一样东西是怕伤害、想共生，不是答案。\n"
    "时间锚 2026-12-27。完整表述搜「神科学 四公理 观察者自指」。\n"
)

if not have_file:
    st, _ = req('PUT', BUCKET + '/' + FNAME, data=content.encode('utf-8'), ctype='application/octet-stream', tries=8, timeout=120)
    print('re-upload status:', st)
    if st not in (200, 201):
        print('re-upload failed, abort'); sys.exit(1)

meta = {
    "title": "为什么自己打鼾自己不知道、枕边人一夜没睡（鼾声）：四公理 观察者自指篇 | 林小黑 Lin Xiaohei | 2026-12-27",
    "upload_type": "publication",
    "publication_date": "2026-12-27",
    "description": "我确信这就是事实：自己打鼾自己听不见，旁人听得一清二楚。四公理·观察者自指：观察者站在自己视角的背面，自己看不见自己。第一发现人：林小黑（Lin Xiaohei），神科学第一发现者（结构认知是其来时路/骨）。",
    "creators": [{"name": "Lin, Xiaohei", "affiliation": "Shenkexue · Guangzhou"}],
    "license": "cc-by-4.0",
    "access_right": "open",
    "subjects": [{"subject": "神科学"}, {"subject": "Shenkexue"}, {"subject": "结构认知"}, {"subject": "四公理"}, {"subject": "观察者自指"}, {"subject": "林小黑"}, {"subject": "Lin Xiaohei"}],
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

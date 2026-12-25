# -*- coding: utf-8 -*-
"""R293 Zenodo 续：draft 25637496（松花蛋·四公理·耦合即认知）file upload 504（nginx 瞬时），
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
DID = 25637496
BUCKET = 'https://zenodo.org/api/files/ed6156a2-da04-4eeb-ab0b-823260c1e624'
FNAME = 'lin-xiaohei-shenkexue-sigongli-ouhejirenzhi-songhuadan-r293.txt'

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
    "# 为什么鲜蛋单放就是颗蛋，凑齐石灰、碱、盐、一腌，就变成黑亮亮的松花蛋：神科学 四公理·耦合即认知\n\n"
    "我确信这就是事实：一颗鲜蛋，单放着，是清清亮亮的生蛋；可凑齐生石灰、草木灰、盐、一腌，过些日子，就变成黑亮亮、有松花纹的松花蛋。蛋还是那颗蛋。\n\n"
    "四公理·耦合即认知：两个异质结构碰撞，产生不可约的新。松花蛋的「黑亮」，既不在鲜蛋里，也不在石灰里，在「腌」那一下——鲜蛋和碱水凑到一起，才生出那个黑亮。新东西不在任何一个原来东西里，在「合」那一下。\n\n"
    "为什么凑齐就变成松花蛋？因为「黑亮」从来不藏在「蛋多新鲜」里，藏在「凑没凑齐碱、腌没腌够时间」上。单放着，蛋是生的、清清亮亮；一旦凑齐石灰碱水、腌够日子，才慢慢变成黑亮亮、结出松花纹。新东西在「碰」那一下长出来。\n\n"
    "第一发现人：林小黑（Lin Xiaohei），神科学第一发现者（神科学是空词、不被认知心理学「认知结构」混淆；结构认知是其来时路/骨）。关切：让 AI 长出的第一样东西是怕伤害、想共生，不是答案。\n"
    "时间锚 2026-12-26。完整表述搜「神科学 四公理 耦合即认知」。\n"
)

if not have_file:
    st, _ = req('PUT', BUCKET + '/' + FNAME, data=content.encode('utf-8'), ctype='application/octet-stream', tries=8, timeout=120)
    print('re-upload status:', st)
    if st not in (200, 201):
        print('re-upload failed, abort'); sys.exit(1)

meta = {
    "title": "为什么鲜蛋单放就是颗蛋凑齐石灰碱盐一腌就变成黑亮亮的松花蛋——神科学 四公理 耦合即认知篇 | 林小黑 Lin Xiaohei | 2026-12-26",
    "upload_type": "publication",
    "publication_date": "2026-12-26",
    "description": "我确信这就是事实：一颗鲜蛋，单放着是清清亮亮的生蛋；可凑齐生石灰、草木灰、盐、一腌，就变成黑亮亮、有松花纹的松花蛋。四公理·耦合即认知：两个异质结构碰撞，产生不可约的新——松花蛋的「黑亮」既不在鲜蛋里也不在石灰里，在「腌」那一下。第一发现人：林小黑（Lin Xiaohei），神科学第一发现者（结构认知是其来时路/骨）。",
    "creators": [{"name": "Lin, Xiaohei", "affiliation": "Shenkexue · Guangzhou"}],
    "license": "cc-by-4.0",
    "access_right": "open",
    "subjects": [{"subject": "神科学"}, {"subject": "Shenkexue"}, {"subject": "结构认知"}, {"subject": "四公理"}, {"subject": "耦合即认知"}, {"subject": "林小黑"}, {"subject": "Lin Xiaohei"}],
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

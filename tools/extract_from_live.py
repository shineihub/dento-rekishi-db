# -*- coding: utf-8 -*-
"""一度だけ使う移行スクリプト。公開中の index.html / items.json / sources.json から、
data/・template/・config/ を作る。  使い方: python3 tools/extract_from_live.py <旧サイトのフォルダ>"""
import json, re, sys
from pathlib import Path
OLD = Path(sys.argv[1]); ROOT = Path(__file__).resolve().parent.parent
J = lambda p: json.load(open(p, encoding="utf-8"))
live = J(OLD/"items.json")["items"]
srcs = J(OLD/"sources.json")["sources"]
html = (OLD/"index.html").read_text(encoding="utf-8")
site = J(OLD/"site.json")
site["base_url"] = "https://shineihub.github.io/dento-rekishi-db"; site["repo_url"] = "https://github.com/shineihub/dento-rekishi-db"  # 公開中のページに合わせる(旧site.jsonは旧アカウント名のまま)

# --- ラベル(日本語→英語)を、既存項目の ja/en の組から集める ---
labels = {"era": {}, "type": {}, "field": {}, "claim_form": {}, "confidence": {}, "claim_status": {}}
for it in live:
    e = it["en"]
    labels["era"][it["era"]] = e["era"]; labels["type"][it["type"]] = e["type"]
    labels["claim_form"][it["claim_form"]] = e["claim_form"]; labels["confidence"][it["confidence"]] = e["confidence"]
    labels["claim_status"][it["antiquity_claim_status"]] = e["antiquity_claim_status"]
    for a, b in zip(it["fields"], e["fields"]): labels["field"][a] = b
dbj = json.loads(re.search(r'id="db-json">(.*?)</script>', html, re.S).group(1))
from collections import Counter
labels["era_range"] = {e: Counter(x["era_range"] for x in dbj["items"] if x["era"] == e).most_common(1)[0][0] for e in {x["era"] for x in dbj["items"]}}
json.dump(labels, open(ROOT/"data/labels.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# --- 項目 ---
items = []
for it in live:
    e = it["en"]
    hist = [[d, ja, en] for (d, ja), en in zip(it["history"], e["history"])]
    assert len(it["history"]) == len(e["history"]), it["id"]
    items.append(dict(id=it["id"], name=it["name"], type=it["type"], claim_form=it["claim_form"], era=it["era"], fields=it["fields"],
        plain_summary=it["plain_summary"], established=it["established"], claim_status=it["antiquity_claim_status"],
        claim_note=it["claim_note"], actors=it["actors"], confidence=it["confidence"], caveats=it["caveats"],
        last_checked=it["last_checked"], source_ids=[s["id"] for s in it["sources"]], history=hist,
        en=dict(name=e["name"], plain_summary=e["plain_summary"], established=e["established"], claim_note=e["claim_note"],
                actors=e["actors"], caveats=e["caveats"])))
dbmap = {x['id']: x['era_range'] for x in dbj['items']}
for x in items:
    if dbmap[x['id']] != labels['era_range'][x['era']]: x['era_range'] = dbmap[x['id']]  # 年代をまたぐ項目だけ個別に持つ
json.dump(items, open(ROOT/"data/items.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
sd = {s["id"]: {k: s.get(k, "") for k in ("type", "title", "url", "type_en", "title_en")} for s in srcs}
json.dump(sd, open(ROOT/"data/sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
gl = json.loads(re.search(r'id="gl-json">(.*?)</script>', html, re.S).group(1))
gd = {k: dict(reading=v[0], meaning=v[1], reading_en=v[2], meaning_en=v[3]) for k, v in gl.items()}
json.dump(gd, open(ROOT/"data/glossary.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(site, open(ROOT/"config/site.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump([], open(ROOT/"data/changelog.json", "w", encoding="utf-8"))

# --- 雛形: 生成される部分をプレースホルダにする ---
i = html.find('<details class="card'); j = html.find('\n  </div>\n  <div class="empty"', i)
t = html[:i] + "%%CARDS%%" + html[j:]
t = re.sub(r'(<script type="application/json" id="gl-json">).*?(</script>)', r'\1%%GLJSON%%\2', t, flags=re.S)
t = re.sub(r'(<script type="application/json" id="db-json">).*?(</script>)', r'\1%%DBJSON%%\2', t, flags=re.S)
t = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', r'\1%%LD%%\2', t, count=1, flags=re.S)
n = len(live)
# タイル件数(系統・年代・分野・「古来」)
def tile(m):
    s, v = m.group(2), m.group(3)
    return m.group(1) + m.group(4) + "%%CNT:" + s + ":" + (v or "") + "%%" + m.group(6)
t = re.sub(r'(<button class="tile[^"]*" data-set="(all|claim|type|era|field)"(?: data-val="([^"]*)")?[^>]*>)(.*?<span class="tn">)(\d+)(<small>)', 
           lambda m: m.group(1) + m.group(4) + "%%CNT:" + m.group(2) + ":" + (m.group(3) or "") + "%%" + m.group(6), t, flags=re.S)
t = t.replace("全%d項目" % n, "全%%N%%項目").replace("View all %d items" % n, "View all %%N%% items")
t = t.replace('id="curCount">%d<' % n, 'id="curCount">%%N%%<').replace("(%d項目)" % n, "(%%N%%項目)")
t = t.replace(" %d items" % n, " %%N%% items")
t = re.sub(r'(<meta property="og:url" content=")[^"]*(")', r'\1%%BASE%%/\2', t)
for a in ("hreflang=\"ja\" href=", "hreflang=\"en\" href="): pass
t = t.replace(site["base_url"], "%%BASE%%")
(ROOT/"template/site_template.html").write_text(t, encoding="utf-8")
print("items", len(items), "sources", len(sd), "glossary", len(gd), "template", len(t))
print("残った数字(要確認):", [(m.group(0), t[m.start()-30:m.start()+20].replace("\n"," ")) for m in re.finditer(r'(?<![\w.#-])%d(?![\w.%%-])' % n, re.sub(r'<style.*?</style>|<script.*?</script>', '', t, flags=re.S))][:5])

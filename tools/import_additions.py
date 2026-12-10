# -*- coding: utf-8 -*-
"""「追加候補」JSON(旧形式: items と new_sources を持つ)を data/ に取り込む。  使い方: python3 tools/import_additions.py <ファイル>
同じIDが既にある場合は止まる(上書きしない)。取り込んだら python3 build.py を実行する。"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
J = lambda p: json.load(open(p, encoding="utf-8"))
add = J(sys.argv[1]); items = J(ROOT/"data/items.json"); src = J(ROOT/"data/sources.json")
have = {i["id"] for i in items}
for s in add["new_sources"]:
    if s["id"] in src and src[s["id"]] != {k: s.get(k, "") for k in ("type", "title", "url", "type_en", "title_en")}:
        sys.exit("出典IDが衝突: " + s["id"])
    src[s["id"]] = {k: s.get(k, "") for k in ("type", "title", "url", "type_en", "title_en")}
for it in add["items"]:
    if it["id"] in have: sys.exit("IDが重複: " + it["id"])
    e = it["en"]; hist = []
    for h, eh in zip(it["history"], e["history"]):
        hist.append([h[0], h[1], eh[1] if isinstance(eh, list) else eh])
    items.append(dict(id=it["id"], name=it["name"], type=it["type"], claim_form=it["claim_form"], era=it["era"], fields=it["fields"],
        plain_summary=it["plain_summary"], established=it["established"], claim_status=it["antiquity_claim_status"], claim_note=it["claim_note"],
        actors=it["actors"], confidence=it["confidence"], caveats=it["caveats"], last_checked=it["last_checked"],
        source_ids=[s["id"] for s in it["sources"]], history=hist,
        en=dict(name=e["name"], plain_summary=e["plain_summary"], established=e["established"], claim_note=e["claim_note"], actors=e["actors"], caveats=e["caveats"])))
json.dump(items, open(ROOT/"data/items.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(src, open(ROOT/"data/sources.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("取り込み", len(add["items"]), "項目 / 出典", len(add["new_sources"]))

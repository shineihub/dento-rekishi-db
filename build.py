# -*- coding: utf-8 -*-
"""data/ と config/ と template/ から docs/ を作る(日英対応)。  使い方: python3 build.py
項目の追加・修正は data/items.json、出典は data/sources.json、用語は data/glossary.json を編集する。
検証(日本語・英語の欠け、出典IDの未登録など)に通らないと、ここで止まる。"""
import json, html as _h, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
J = lambda p: json.load(open(ROOT/p, encoding="utf-8"))
esc = lambda s: _h.escape(s, quote=True)
ITEMS = J("data/items.json"); SRC = J("data/sources.json"); GL = J("data/glossary.json")
LAB = J("data/labels.json"); CFG = J("config/site.json"); CHG = J("data/changelog.json")

ERA_ORDER = ["古代", "中世", "近世", "明治", "大正", "昭和初期", "昭和戦中", "昭和戦後", "平成以降", "年代不明"]
ERA_CLS = dict(zip(ERA_ORDER, ["e7", "e8", "e9", "e1", "e2", "e3", "e4", "e5", "e6", "e10"]))
CONF_CLS = {"確認済": "ok", "要確認": "warn", "確認不可": "ng"}
CLAIM_CODE = {"出典で確認": "C", "間接・部分的": "P", "未確認": "N"}
FIELDS = ["マナー", "習慣", "歴史", "文化", "宗教"]
TYPES = ["近代の創作", "外来・移民の歴史", "宗教史の流れ", "制度の経緯", "戦争の記録", "地域でちがう"]

def validate():
    err = []; ids = set()
    for r in ITEMS:
        i = r["id"]
        if i in ids: err.append(f"{i}: IDが重複")
        ids.add(i)
        for k in ("name", "plain_summary", "established", "claim_note", "actors", "caveats"):
            if not str(r.get(k, "")).strip(): err.append(f"{i}: 日本語の {k} が空")
            if not str(r["en"].get(k, "")).strip(): err.append(f"{i}: 英語(en)の {k} が空")
        if r["era"] not in LAB["era"] or r["era"] not in ERA_ORDER: err.append(f"{i}: 不明な年代 {r['era']}")
        if r["type"] not in TYPES or r["type"] not in LAB["type"]: err.append(f"{i}: 不明な系統 {r['type']}")
        if r["claim_form"] not in LAB["claim_form"]: err.append(f"{i}: 主張のかたち「{r['claim_form']}」の英訳が data/labels.json にない")
        if r["confidence"] not in CONF_CLS: err.append(f"{i}: 不明な確度 {r['confidence']}")
        if r["claim_status"] not in CLAIM_CODE: err.append(f"{i}: 不明な古来の主張 {r['claim_status']}")
        for f in r["fields"]:
            if f not in FIELDS: err.append(f"{i}: 不明な分野 {f}")
        for s in r["source_ids"]:
            if s not in SRC: err.append(f"{i}: 出典 {s} が sources.json にない")
        if r["confidence"] == "確認済" and len(r["source_ids"]) < 2: err.append(f"{i}: 確認済なのに出典が2件未満")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["last_checked"]): err.append(f"{i}: last_checked の形式が不正")
        for h in r["history"]:
            if len(h) != 3 or not all(h): err.append(f"{i}: history は [日付, 日本語, 英語] の3つ組")
    for s, v in SRC.items():
        for k in ("type", "title", "type_en", "title_en"):
            if not v.get(k, "").strip() and (k.endswith("en") or k in ("type", "title")): err.append(f"出典 {s}: {k} が空")
        if v.get("url") and not v["url"].startswith("http"): err.append(f"出典 {s}: URLが不正")
    for k, v in GL.items():
        for f in ("reading", "meaning", "reading_en", "meaning_en"):
            if not v.get(f, "").strip(): err.append(f"用語 {k}: {f} が空")
    if err: print("\n".join(err)); sys.exit("検証に失敗しました")
validate()

def br(s): return esc(s).replace("\n", "<br>")
def bi(ja, en, brk=False):
    f = br if brk else esc
    return f'<span lang="ja">{f(ja)}</span><span lang="en">{f(en)}</span>'

used = [s for r in ITEMS for s in r["source_ids"]]
for r in ITEMS: r["_sort"] = ERA_ORDER.index(r["era"])
CARDS_SRC = sorted(ITEMS, key=lambda r: r["_sort"])  # 年代順(同じ年代の中は data/items.json の並び)

def card(r):
    e = r["en"]; L = LAB; I = r["id"]
    conf = r["confidence"]; cc = CLAIM_CODE[r["claim_status"]]
    fl_ja = "・".join(r["fields"]); fl_en = ", ".join(L["field"][f] for f in r["fields"])
    hist = "".join(f'<li><b>{h[0]}</b> {bi(h[1], h[2])}</li>' for h in r["history"])
    srcs = ""
    for s in r["source_ids"]:
        v = SRC[s]
        t = f'<span class="sid">{s}</span> <span class="stype">{bi(v["type"], v["type_en"])}</span> '
        t += (f'<a href="{esc(v["url"])}" target="_blank" rel="noopener noreferrer">{bi(v["title"], v["title_en"])}</a>' if v.get("url") else bi(v["title"], v["title_en"]))
        srcs += f"<li>{t}</li>"
    return f'''<details class="card {ERA_CLS[r["era"]]}" id="{I}" data-era="{r["era"]}" data-type="{r["type"]}" data-fields="{" ".join(r["fields"])}" data-claim="{cc}" data-conf="{conf}">
<summary><span class="cid">{I}</span><span class="cmain"><span class="cname">{bi(r["name"], e["name"])}</span><span class="cplain">{bi(r["plain_summary"], e["plain_summary"])}</span></span>
<span class="cbadges"><span class="b era">{bi(r["era"], L["era"][r["era"]])}</span><span class="b typ">{bi(r["type"], L["type"][r["type"]])}</span><span class="b conf {CONF_CLS[conf]}"><span lang="ja">確度:</span><span lang="en">Confidence: </span>{bi(conf, L["confidence"][conf])}</span><span class="b claim c{cc}"><span lang="ja">古来の主張:</span><span lang="en">Claim of antiquity: </span>{bi(r["claim_status"], L["claim_status"][r["claim_status"]])}</span></span></summary>
<div class="cbody"><dl>
<dt>{bi("系統", "Category")}</dt><dd>{bi(r["type"], L["type"][r["type"]])}</dd>
<dt>{bi("分野", "Field")}</dt><dd>{bi(fl_ja, fl_en)}</dd>
<dt>{bi("主張のかたち", "Form of the claim")}</dt><dd>{bi(r["claim_form"], L["claim_form"][r["claim_form"]])}</dd>
<dt>{bi("くわしい解説", "Detailed explanation")}</dt><dd>{bi(r["established"], e["established"], True)}</dd>
<dt>{bi("よく聞く言い方", "Commonly heard claim")}</dt><dd>{bi(r["claim_note"], e["claim_note"], True)}</dd>
<dt>{bi("かかわった人・組織", "People and organizations involved")}</dt><dd>{bi(r["actors"], e["actors"], True)}</dd>
<dt>{bi("気をつけたい点・別の見方", "Points to note and other views")}</dt><dd>{bi(r["caveats"], e["caveats"], True)}</dd>
</dl><div class="lastchk"><span lang="ja">最終確認日:</span><span lang="en">Last checked: </span>{r["last_checked"]}<details class="hist"><summary>{bi("更新内容を見る", "See what was updated")}</summary><ul>{hist}</ul></details></div><h4>{bi("出典", "Sources")}</h4><ul class="srcs">{srcs}</ul><p class="perma"><a href="#{I}">{bi("この項目へのリンク", "Link to this item")} #{I}</a></p></div></details>'''

def jitem(r):
    L = LAB; e = r["en"]
    en = dict(name=e["name"], plain_summary=e["plain_summary"], established=e["established"], claim_note=e["claim_note"], actors=e["actors"], caveats=e["caveats"],
              era=L["era"][r["era"]], type=L["type"][r["type"]], fields=[L["field"][f] for f in r["fields"]], claim_form=L["claim_form"][r["claim_form"]],
              confidence=L["confidence"][r["confidence"]], antiquity_claim_status=L["claim_status"][r["claim_status"]], history=[h[2] for h in r["history"]])
    sources = [dict(id=s, type=SRC[s]["type"], title=SRC[s]["title"], url=SRC[s].get("url", ""), title_en=SRC[s]["title_en"], type_en=SRC[s]["type_en"]) for s in r["source_ids"]]
    return dict(id=r["id"], name=r["name"], type=r["type"], claim_form=r["claim_form"], era=r["era"], era_range=r.get("era_range") or L["era_range"][r["era"]],
        fields=r["fields"], plain_summary=r["plain_summary"], established=r["established"], antiquity_claim_status=r["claim_status"],
        claim_note=r["claim_note"], actors=r["actors"], confidence=r["confidence"], caveats=r["caveats"], last_checked=r["last_checked"],
        history=[[h[0], h[1]] for h in r["history"]], en=en, sources=sources)

N = len(ITEMS)
CNT = {"all": N, "claim": sum(1 for r in ITEMS if r["claim_status"] == "出典で確認")}
for e in ERA_ORDER: CNT["era:" + e] = sum(1 for r in ITEMS if r["era"] == e)
for f in FIELDS: CNT["field:" + f] = sum(1 for r in ITEMS if f in r["fields"])
for t in TYPES: CNT["type:" + t] = sum(1 for r in ITEMS if r["type"] == t)
CNT["all:"] = N; CNT["claim:"] = CNT["claim"]
LAST = max(r["last_checked"] for r in ITEMS)
BASE = (CFG.get("base_url") or "").rstrip("/"); REPO = CFG.get("repo_url", "")
ld = {"@context": "https://schema.org", "@type": "Dataset", "name": CFG["site_name"] + "データベース",
 "description": f"日本の「伝統」をめぐる思い込み({N}項目)。近代に作られたのに古来とされるもの、外来・移民の長い歴史、神仏習合などの宗教史、制度の経緯、戦争の記録を、出典・確度・反対の見方つきで整理したデータ。",
 "inLanguage": ["ja", "en"], "alternateName": "Traditions and History of Japan That Even Adults Get Wrong", "dateModified": LAST,
 "keywords": ["創られた伝統", "Invention of Tradition", "神仏習合", "渡来人", "日本"]}
gl_out = {k: [v["reading"], v["meaning"], v["reading_en"], v["meaning_en"]] for k, v in GL.items()}
SAFE = lambda s: s.replace("</", "<\\/")
page = (ROOT/"template/site_template.html").read_text(encoding="utf-8")
page = re.sub(r"%%CNT:([a-z]+):([^%]*)%%", lambda m: str(CNT[m.group(1) + (":" + m.group(2) if m.group(2) else "")] if (m.group(1) + (":" + m.group(2) if m.group(2) else "")) in CNT else CNT[m.group(1)]), page)
fill = {"%%CARDS%%": "\n".join(card(r) for r in CARDS_SRC), "%%N%%": str(N), "%%BASE%%": BASE, "%%REPO%%": REPO,
        "%%LD%%": json.dumps(ld, ensure_ascii=False), "%%GLJSON%%": SAFE(json.dumps(gl_out, ensure_ascii=False)),
        "%%DBJSON%%": SAFE(json.dumps({"retrieved": LAST, "items": [jitem(r) for r in CARDS_SRC]}, ensure_ascii=False))}
for k, v in fill.items(): page = page.replace(k, v)
left = re.findall(r"%%[^%]+%%", page)
if left: sys.exit("未置換のプレースホルダ: " + ", ".join(sorted(set(left))))
OUT = ROOT/"docs"; OUT.mkdir(exist_ok=True)
(OUT/"index.html").write_text(page, encoding="utf-8")
(OUT/"data.json").write_text(json.dumps({"retrieved": LAST, "glossary": GL, "items": [jitem(r) for r in CARDS_SRC]}, ensure_ascii=False, indent=1), encoding="utf-8")
(OUT/".nojekyll").write_text("", encoding="utf-8")
U = BASE or "__BASE_URL__"
PUB = max([r["last_checked"] for r in ITEMS] + [h[0] for r in ITEMS for h in r["history"]])
cc = {c: sum(1 for r in ITEMS if r["confidence"] == c) for c in ("確認済", "要確認", "確認不可")}
(OUT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {U}/sitemap.xml\n", encoding="utf-8")
(OUT/"sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{U}/</loc><lastmod>{LAST}</lastmod></url></urlset>\n', encoding="utf-8")
ja_lines = "\n".join(f'- {r["id"]} {r["name"]} [{r["era"]}・{r["confidence"]}] 最終確認日 {r["last_checked"]}' for r in CARDS_SRC)
en_lines = "\n".join(f'- {r["id"]} {r["en"]["name"]} [{LAB["era"][r["era"]]}, {LAB["confidence"][r["confidence"]]}] last checked {r["last_checked"]}' for r in CARDS_SRC)
(OUT/"llms.txt").write_text(f"""# {CFG["site_name"]}

公開日: {PUB} / 項目数: {N} (確認済 {cc["確認済"]}・要確認 {cc["要確認"]}・確認不可 {cc["確認不可"]})

引用時は項目ID・確度・各項目の最終確認日を添えてください。確度の定義: 確認済=独立した複数の出典が一致、要確認=単一系統・本文未読・見解が分かれる、確認不可=裏付け未発見。

データ: {U}/data.json

{ja_lines}

## English

Traditions and History of Japan That Even Adults Get Wrong: a reference database of {N} items about common misconceptions on Japanese tradition and history, each with sources, a confidence mark (Confirmed / Needs checking / Not confirmable), caveats and a last-checked date. English text is a machine translation (by Claude) of the Japanese original and is in the en object of each item in data.json. Add ?lang=en to the page URL for the English view.

{en_lines}
""", encoding="utf-8")
import shutil
for f in (ROOT/"static").glob("*"):
    if f.is_file(): shutil.copy(f, OUT/f.name)  # og.png・Googleの所有確認ファイルなど、そのまま置くもの
print("OK", N, "items; last_checked", LAST, "; sources used", len(set(used)), "of", len(SRC))

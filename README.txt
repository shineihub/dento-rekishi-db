おとなでも間違う日本の伝統・歴史  更新手順(日英対応・再構築版)

■ 基本の考え方
  データ(日本語と英語)は data/ に置き、build.py が docs/ を作る。docs/ は直接直さない。
  英語は、項目ごとの en(name, plain_summary, established, claim_note, actors, caveats)と、
  出典・用語集の英訳欄に持つ。英語が1つでも空だと build.py が止まり、どの項目かを表示する。
  → 英語版が欠けたまま公開されることはない。

■ ファイルの構成
  data/items.json      全項目。ここに追加・修正する(ひな形: data/_item_template.json)
  data/sources.json    出典 ID → type / title / url / type_en / title_en
  data/glossary.json   用語集 用語 → reading / meaning / reading_en / meaning_en
  data/labels.json     系統・年代・分野などの日本語→英語の対訳(新しい「主張のかたち」を作ったらここに足す)
  data/changelog.json  全体の更新履歴(現在は画面に出していない。空でよい)
  config/site.json     サイト名・公開URL・リポジトリURL
  template/            ページの雛形(%%…%% の部分が自動で入る。見た目を変えるのはここ)
  static/              og.png など、そのまま docs/ に置くファイル
  tools/               移行・取り込み用の補助スクリプト
  build.py             docs/ を作る

■ 項目を足す
  1. 出典を data/sources.json に足す(ID は重ならない番号。url は、実際に開いて確認できたものだけ。なければ "")。
  2. data/items.json に、ひな形をコピーして足す。source_ids に出典IDを並べる。
     history は [日付, 日本語, 英語] の3つ組。
  3. 用語に読みがなを付けたいときは data/glossary.json に足す(日英4欄とも必須)。
  4. ターミナルで  python3 build.py
     → 検証に通ると docs/ ができる。通らないと、理由が出て止まる。
  5. docs/ の中身をGitHubの docs フォルダに置く(公開元は main / docs)。

  まとめて取り込みたいとき: python3 tools/import_additions.py <追加候補.json>

■ 確度の付け方(サイトの定義と同じ)
  確認済 : 複数の独立した出典で一致(辞典の集約は1系統)。出典2件未満だと build.py が止まる
  要確認 : 出典が1系統、本文未読、または見解が分かれる
  確認不可: 検索では裏づけが得られなかった

■ 注意
  - og.png の画像には項目数が描かれている。増減したら作り直して static/ に置く(現在は108項目の版)。
  - 年代の区分(古代〜年代不明)・系統(6種)・分野(5種)を増やすときは、template/ のタイル部分と
    build.py の ERA_ORDER / TYPES / FIELDS も直す。
  - 年代をまたぐ項目(例 R13)は、項目に "era_range" を書くと、その表記になる。
  - 旧サイトの items.json 等から作り直したいとき: python3 tools/extract_from_live.py <旧フォルダ>
    (data/ を上書きするので、追加後は使わない)

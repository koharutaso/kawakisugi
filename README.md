# 空気乾きすぎ

「乾燥注意報、今日で何日連続？それは歴代何位？」がひと目でわかる非公式サイト。「いつまで降るん」の姉妹サイト。

- `public/` … サイト本体（Cloudflare Pages の Build output directory は `public`）
- `areas.py` … 57の街と、気象庁の区域コードの対応
- `update.py` … 気象庁防災情報XMLから `public/data.json` を作る。おかしな値なら書き込まずに失敗する
- `template.html` と `pages.py` … トップページと街ごとの57ページのひな型と、それを作るプログラム。見た目を変えたら `python3 pages.py`
- `site.json` … 公開先のURL。`index` が false の間は検索結果に出さない。`ga4` と `gsc` は計測とSearch Consoleの番号
- `public/og/` … SNSで共有されたときの画像。描き直しは `tools/og.py`、そのあと `pages.py` の `OG_VER` を増やす
- `state.json` … 過去の集計と、いま続いている注意報
- `tools/history.txt` … 2012年12月〜2026年12月の集計（最初に `state.json` を作ったときの元）
- `.github/workflows/update.yml` … 3時間ごとの自動更新。失敗するとGitHubからメールが届く

1回の連続 = 発表から解除まで。発表の日も解除の日も1日と数える。
2026年5月末〜6月は、元のデータベースに新旧の電文が二重に入っているため、30分以内に始まった同じ区域の記録は先に出たほうだけを使った。

出典：気象庁防災情報XML、国立情報学研究所「特別警報・警報・注意報データベース」（北本朝展、CC BY 4.0）を加工して作成。
東京の2012年1月までの28日以上の記録は、気象庁天気相談所調べとして報じられたもの。

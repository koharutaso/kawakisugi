"""data.json から、トップページと街ごとのページ（57枚）、sitemap を作る。"""
import datetime as dt, html, json, re, sys
from pathlib import Path

from areas import A, MAIN

ROOT = Path(__file__).parent
PUB = ROOT / "public"
CONF = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
SITE = CONF["url"].rstrip("/")   # 例 https://example.com
INDEX = CONF["index"]            # false の間は検索結果に出さない
GA4, GSC = CONF["ga4"], CONF["gsc"]   # GA4 の測定ID（G-…）と、Search Console の確認用の文字列。空なら何も入れない
if (GA4 and not re.fullmatch(r"G-[A-Z0-9]+", GA4)) or re.search(r'[<>"\s]', GSC):
    raise SystemExit("site.json の ga4 か gsc の形がおかしい")
GA_JS = f'''<script async src="https://www.googletagmanager.com/gtag/js?id={GA4}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA4}',{{allow_google_signals:false,allow_ad_personalization_signals:false}});
document.getElementById('share').addEventListener('click',()=>gtag('event','share',{{method:'X',content_type:'town',item_id:document.getElementById('place').value}}))</script>
''' if GA4 else ""
GA_NOTE = '''<p>どれくらい見られているかを知るために、Google アナリティクスを使っています。Cookieを使って閲覧の情報（見たページ、おおよその地域、端末の種類など）がGoogleに送られますが、名前などはわかりません。<a href="https://policies.google.com/technologies/partner-sites?hl=ja">Googleでの使われ方</a>を見たり、<a href="https://tools.google.com/dlpage/gaoptout?hl=ja">計測を止めたり</a>できます。</p>
''' if GA4 else ""
OG_VER = 1     # 画像を描き直したら増やす（Xなどが古い画像を使い回すため）
OG_MAX = 100   # public/og/ に用意してある日数の上限
C = {k: v[:3] for k, v in A.items()}
SINCE = "2012年12月"   # 記録の始まり
D = dt.date.fromisoformat
ymd = lambda s: "{0.year}/{0.month}/{0.day}".format(D(s))
md = lambda s: "{0.month}/{0.day}".format(D(s))
span = lambda a, b: f"{ymd(a)}〜{md(b) if a[:4] == b[:4] else ymd(b)}"


def full(k):
    _, name, pref = C[k]
    return name if name == pref else f"{name}（{pref}）"


SAY = ["いまは出てない", "カサカサ！", "カッサカサ！", "カラカラ！", "カラッカラ！！"]   # app.js と同じ
level = lambda n: sum(n >= x for x in (1, 3, 7, 14))


def calc(s, today):
    """app.js の prep() と同じ計算"""
    n = (D(today) - D(s["cur"])).days + 1 if s["cur"] else 0
    rank = 1 + sum(c for k, c in s["h"].items() if int(k) > n)
    return dict(n=n, rank=f"{rank:,}位" + ("タイ" if s["h"].get(str(n)) else ""), left=s["top"][0][0] - n,
                wet=(D(today) - D(s["last"])).days, start=s["cur"])


def image(slug, n):
    """街の名前入り → 名前なし → トップ用 の順に、ある画像を使う"""
    return next(p for p in (f"{slug}/{n}", str(n), "top") if (PUB / "og" / f"{p}.png").exists())


def decorate(data):
    for s in data["st"]:
        s["slug"], s["full"], s["area"] = C[s["id"]][0], full(s["id"]), A[s["id"]][3]
        t, old = s["top"], any(x[1] < "2012-12" for x in s["top"])
        s["about"] = (f"{s['full']}の乾燥注意報は、{t[0][0]}日連続（{span(t[0][1], t[0][2])}）が最長。2番目は{t[1][0]}日（{span(t[1][1], t[1][2])}）、3番目は{t[2][0]}日（{span(t[2][1], t[2][2])}）だよ。"
                      + ("東京だけは、1967年からの長い記録も入れてる。" if old else f"{SINCE}からの記録で比べてる。"))


def fill(tpl, v):
    raw = {"CANON", "TOP", "TOWNS", "GA_JS", "GA_NOTE"}
    out = re.sub(r"\{\{(\w+)\}\}", lambda m: v[m[1]] if m[1] in raw else html.escape(str(v[m[1]])), tpl)
    return out


def view(s, data, root):
    c = calc(s, data["today"])
    n, top = c["n"], s["top"]
    m = top[0]
    if n:
        sub = f"{md(c['start'])}から、乾燥注意報が出っぱなし"
        rk = "歴代1位、更新中！！" if c["left"] < 0 else "歴代1位に並んだ！！" if c["left"] == 0 else f"歴代 {c['rank']}"
        rk2 = f"1位は{m[0]}日連続（{ymd(m[1])}から）。あと{c['left']}日で並ぶ" if c["left"] > 0 else f"これまでの1位は{m[0]}日連続（{ymd(m[1])}から）"
        og = f"{s['full']}、" + (f"乾燥注意報が{n}日連続！" if n > 1 else "乾燥注意報が出て1日目。") + ("歴代1位！！" if c["left"] <= 0 else f"歴代{c['rank']}")
    else:
        sub = f"最後は{md(s['last'])}まで" + (f"。{md(data['season'])}からは合計{s['season']}日" if s["season"] else "") if c["wet"] else "乾燥注意報は、今日解除されたよ"
        rk, rk2 = f"歴代1位は {m[0]}日連続", span(m[1], m[2])
        og = f"{s['full']}の乾燥注意報、歴代1位は{m[0]}日連続"
    rows = "".join(f'<li><span class="pop">{1 + sum(u[0] > t[0] for u in top) + (n > t[0])}</span><div class="b" style="--w:{max(3, t[0] / max(m[0], n) * 100):.1f}%"><span><b>{t[0]}日</b>{span(t[1], t[2])}</span></div></li>' for t in top)
    towns = "".join(f'<a href="{root}{C[k][0]}/" data-id="{k}">{C[k][1]}</a>' for k in C)
    return c, og, dict(NUM=n, UNIT="日連続", ON="on" if n else "", SAY=SAY[level(n)], SUB=sub, RK=rk, RK2=rk2,
                       TH=f"{C[s['id']][1]}の歴代トップ10", TOP=rows, ABOUT=s["about"], TOWNS=towns,
                       CLOCK=f"{md(data['today'])} {data['clock']}に確認", ROOT=root, GA_JS=GA_JS if root else "", GA_NOTE=GA_NOTE if root else "")


def write(data, preview=None):
    """リンクや部品の場所は必ず / から書く。街を選ぶとURLが変わるので、相対で書くと迷子になる。
    preview は、別の場所で見本を開くためのトップページだけを書き出す先"""
    root = "" if preview else "/"
    tpl = (ROOT / "template.html").read_text(encoding="utf-8")
    st = {s["id"]: s for s in data["st"]}
    if set(st) != set(C):
        raise RuntimeError("街の一覧が合わない")
    canon = lambda path: f'<link rel="canonical" href="{SITE}{path}"><meta property="og:url" content="{SITE}{path}">\n' if INDEX else '<meta name="robots" content="noindex">\n'
    files = {}
    _, _, v = view(st["130010"], data, root)
    title = "空気乾きすぎ｜乾燥注意報、今日で何日連続？歴代何位？"
    v.update(TITLE=title, OGT=title, H1="乾燥注意報、今日で何日連続？ それ、歴代何位？", PLACE="", HOME=root or "./", CANON=canon("/"), IMG=f"{SITE}/og/top.png?v={OG_VER}",
             DESC="乾燥注意報の連続記録が見やすいサイト。東京、大阪など全国57の街で、乾燥注意報が今日で何日連続か、それが歴代何位かがひと目でわかる。毎日自動で更新。")
    files["index.html"] = fill(tpl, v)
    if GSC:
        files["index.html"] = files["index.html"].replace("<meta name=\"viewport\"", f'<meta name="google-site-verification" content="{GSC}">\n<meta name="viewport"', 1)
    if preview:
        Path(preview).write_text(files["index.html"], encoding="utf-8")
        return
    files["404.html"] = '''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><title>ページが見つからない｜空気乾きすぎ</title><meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="/icon.svg" type="image/svg+xml">
<link href="https://fonts.googleapis.com/css2?family=Mochiy+Pop+One&display=swap" rel="stylesheet"><link rel="stylesheet" href="/style.css"></head>
<body><div class="in" style="min-height:100vh;display:grid;place-content:center;justify-items:center;text-align:center;gap:18px">
<img src="/icon.svg" alt="" width="170" height="170"><h1 style="font-size:30px">ここはもう干上がったみたい</h1>
<a class="pop" href="/" style="background:var(--ink);color:#fff;text-decoration:none;border-radius:99px;padding:15px 28px">トップへもどる</a></div></body></html>
'''
    for k, s in st.items():
        slug, name, _ = C[k]
        c, og, v = view(s, data, "/")
        m = s["top"][0]
        v.update(TITLE=f"{full(k)}の乾燥注意報は今日で何日連続？歴代何位？｜空気乾きすぎ", OGT=og, H1=f"{full(k)}の乾燥注意報は今日で何日連続？",
                 PLACE=k, HOME="/", CANON=canon(f"/{slug}/"), IMG=f"{SITE}/og/{image(slug, c['n'])}.png?v={OG_VER}",
                 DESC=f"{full(k)}の乾燥注意報の連続日数を毎日自動で更新。いまの連続が歴代何位かひと目でわかる。最長記録は{m[0]}日連続（{span(m[1], m[2])}）。歴代トップ10と最近30日の様子も。")
        files[f"{slug}/index.html"] = re.sub(r'<meta name="claude:search".*\n', "", fill(tpl, v))
    if INDEX:
        u = "".join(f"<url><loc>{SITE}/{p}</loc><lastmod>{data['today']}</lastmod></url>\n" for p in [""] + [f"{C[k][0]}/" for k in C])
        files["sitemap.xml"] = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{u}</urlset>\n'
        files["robots.txt"] = f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n"
    if not all((PUB / "og" / f"{i}.png").exists() for i in [*range(OG_MAX + 1), "top"]):
        raise RuntimeError("public/og/ の画像が足りない")
    for name, text in files.items():
        f = PUB / name
        f.parent.mkdir(exist_ok=True)
        f.write_text(text, encoding="utf-8")


if __name__ == "__main__" and len(sys.argv) > 1:      # python3 pages.py 見本.html
    write(json.loads((PUB / "data.json").read_text(encoding="utf-8")), preview=sys.argv[1])
elif __name__ == "__main__":     # 見た目だけ変えたとき用（データはそのまま）
    p = PUB / "data.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    decorate(data)
    p.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace('},{', '},\n{'), encoding="utf-8")
    write(data)

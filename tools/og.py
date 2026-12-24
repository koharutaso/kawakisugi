"""共有用の画像 public/og/*.png とアイコンを描く（見た目を変えたときだけ手で動かす）。
使い方: python3 tools/og.py MochiyPopOne-Regular.ttf   （Playwright と Chrome が必要）
--見本 で数枚だけ試し描き、--アイコン でアイコンだけ描き直す。"""
import base64, io, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import json
import pages
from PIL import Image
from playwright.sync_api import sync_playwright
PUB = Path(__file__).parent.parent / "public"
font = base64.b64encode(Path(sys.argv[1]).read_bytes()).decode()
js = (PUB / "app.js").read_text(encoding="utf-8")
i = js.index("boot().catch")
js = js[:i] + "window.X={tank,head,say:n=>SAY[L(n)]};\n}"
land = re.search(r'<svg id="land".*?</svg>', (PUB.parent / "template.html").read_text(encoding="utf-8"))[0]
page = """<meta charset="utf-8"><style>@font-face{font-family:M;src:url(data:font/ttf;base64,%s)}
:root{--pop:M}*{box-sizing:border-box}body{margin:0;width:1200px;height:630px;background:linear-gradient(#ff9d45,#ffc06a 60%%);color:#43243f;font-family:M;position:relative;overflow:hidden}
#land{position:absolute;left:0;bottom:0;width:1200px;height:390px}#tank{position:absolute;right:20px;top:92px;height:516px;overflow:visible}.weed{transform:translate(462px,512px)}
.hd{position:absolute;left:40px;top:22px;display:flex;align-items:center;gap:22px;white-space:nowrap}.logo{font-size:36px}
.hd b{font-weight:400;font-size:54px;line-height:1.1;background:#fff3a8;border-radius:22px;padding:8px 24px 12px;transform:rotate(-1.5deg);box-shadow:0 6px 0 #e8923a}.hd b:empty{display:none}
.l{position:absolute;left:40px;top:122px;width:720px}.n{display:flex;align-items:baseline;gap:18px;margin-top:4px;padding-left:10px}#lab{display:inline-flex;align-items:center;gap:14px;white-space:nowrap;font-size:88px;line-height:1.2;border-radius:28px;padding:8px 28px 14px 20px;transform:rotate(-1.5deg);background:#d63a22;color:#fff}#lab svg{width:92px}.zero #lab{background:#fff;color:#43243f}
#n{position:relative;font-size:250px;line-height:1;color:#fff;-webkit-text-stroke:24px #43243f;paint-order:stroke fill}
.three #n{font-size:190px}.three #u{font-size:70px}#n::after{content:attr(data-n);position:absolute;left:0;top:0;color:transparent;-webkit-text-stroke:0;background:CRACK 0 0/.62em;-webkit-background-clip:text;background-clip:text}#u{font-size:84px}#s{font-size:76px;line-height:1.1;margin-top:4px;white-space:nowrap}
.top .l{top:58px}.top #t{font-size:126px;line-height:1.2;white-space:pre;text-align:left;padding-left:14px}.top .q{display:inline-block;background:#fff3a8;border-radius:34px;padding:16px 36px;font-size:54px;line-height:1.35;margin-top:20px;transform:rotate(-1.5deg);box-shadow:0 8px 0 #e8923a;white-space:pre}
#bg{position:absolute;inset:0}
.w{position:absolute;left:0;right:0;bottom:0;height:22px;background:radial-gradient(circle at 24px 28px,#fff 27px,#0000 28px) 0 0/48px 22px repeat-x}
</style><body data-root="" data-place="">LAND<div class=hd id=hd><b id=pl></b><span class=logo>空気乾きすぎ</span></div><div class=l id=l></div><svg id="tank" viewBox="0 0 480 540"></svg><div class=w></div><script>%s</script>""" % (font, js)
crack = re.search(r'url\("data:image/svg\+xml.*?"\)', (PUB / "style.css").read_text(encoding="utf-8"))[0]
page = page.replace("LAND", land, 1).replace("CRACK", crack, 1)
DRAW = """n=>{const R=n>30?Math.max(40,n+4):30,top=n==='top';document.body.className=top?'top':n>99?'three':n?'':'zero';hd.hidden=top;hd.style.display=top?'none':'';l.innerHTML=top?'<div id=t>空気\\n　乾きすぎ</div><div class=q>乾燥注意報、何日連続？\\nそれ、歴代何位？</div>':`<div id=lab>${WARN}乾燥注意報</div><div class=n><span id=n data-n=${n}>${n}</span><span id=u>日連続</span></div><div id=s>${X.say(n)}</div>`;
X.tank({n:top?14:n,max:[R],top:[[R]]})}"""

warn = re.search(r'<p id="lab">(<svg.*?</svg>)', (PUB.parent / "template.html").read_text(encoding="utf-8"))[1]
DRAW = DRAW.replace("${WARN}", warn)

HEAD = (0, 0, 760, 116)      # 街の名前が入る範囲


def shot(g):
    return Image.open(io.BytesIO(g.screenshot(animations="disabled"))).convert("RGB")


def save(b, path, colors=64):
    b.quantize(colors, dither=0).save(path)


def place(k):
    _, name, pref = pages.C[k]
    return name if name == pref else f"{pref}・{name}"


with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome")
    g = b.new_page(viewport=dict(width=1200, height=630))
    g.set_content(page); g.evaluate("document.fonts.load('20px M')"); g.wait_for_timeout(400)
    ICON = "--アイコン" in sys.argv
    if not ICON:
        g.evaluate(DRAW, "top"); save(shot(g), PUB / "og" / "top.png")
    # 街ごとに「歴代1位＋15日」まで。それを超えたら名前なしの画像を使う
    st = {s["id"]: s for s in json.loads((PUB / "data.json").read_text(encoding="utf-8"))["st"]}
    limit = {k: min(100, max(30, st[k]["top"][0][0] + 12)) for k in pages.C}
    g.evaluate(DRAW, 5)
    heads = {}
    for k in [] if ICON else ["", *pages.C]:
        g.evaluate("t=>{pl.textContent=t;pl.style.fontSize=t.length>7?'45px':''}", place(k) if k else "")
        heads[k] = shot(g).crop(HEAD)
        w = g.evaluate("hd.getBoundingClientRect().right")
        assert w < 750, (place(k), w)
    g.evaluate("pl.textContent='東京'")
    if "--見本" in sys.argv:
        for n in (0, 5, 28, 100):
            g.evaluate(DRAW, n); shot(g).save(f"/tmp/w/og{n}.png")
        g.evaluate(DRAW, "top"); shot(g).save("/tmp/w/ogtop.png"); sys.exit()
    count = 0
    for n in range(0 if ICON else 101):
        g.evaluate(DRAW, n)
        base = shot(g).quantize(64, dither=0)      # 色の一覧は全街で共通
        for k, h in heads.items():
            if k and n > limit[k]:
                continue
            im = base.copy(); im.paste(h.quantize(palette=base, dither=0), HEAD[:2])
            f = PUB / "og" / (pages.C[k][0] if k else "") / f"{n}.png"
            f.parent.mkdir(exist_ok=True); im.save(f, compress_level=9); count += 1
    print(count, "枚")
    # アイコン。タブの小ささでもラクダとわかるように、こぶと首を大きく描く
    face, I, S = g.evaluate("X.head(0)"), "#43243f", "#d98d4b"
    st = f'stroke="{I}" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'
    neck = lambda w, c: f'<path d="M50 68Q27 70 28 48V38" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="24" fill="#ffe08f"/>
<path d="M49 87V72M81 87V72" stroke="{I}" stroke-width="19" stroke-linecap="round"/>
<path d="M39 65Q39 55 49 51Q54 47 56 36Q59 23 67 23Q75 23 78 36Q80 47 86 51Q93 55 93 65Q93 79 80 79H52Q39 79 39 65z" fill="{S}" {st}/>
<path d="M49 87V72M81 87V72" stroke="{S}" stroke-width="9" stroke-linecap="round"/>
<path d="M56 36Q57 21 67 21Q77 21 78 36L72 33L67 38L62 33z" fill="#8a4b2a" {st}/>
{neck(23, I)}{neck(13, S)}<g transform="translate(29 34) scale(.35)">{face}</g></svg>'''
    (PUB / "icon.svg").write_text(svg, encoding="utf-8")
    g.set_viewport_size(dict(width=180, height=180))
    g.set_content(f'<style>body{{margin:0;background:#ffe08f}}svg{{width:180px;display:block}}</style>{svg}')
    save(shot(g), PUB / "icon.png")
    b.close()

#!/usr/bin/env python3
"""気象庁が配る警報・注意報のXMLを読み、public/data.json を作り直す。

state.json … 区域ごとの、終わった連続の集計（日数ごとの回数、歴代トップ10）、この冬の記録、続いている注意報の始まり
public/data.json … サイトが読むファイル

1回の連続 = 乾燥注意報が発表されてから解除されるまで。発表の日も解除の日も1日と数える。
途中で解除されたら、同じ日に出直しても別の連続とする（気象台の「継続日数」と同じ考えかた）。
- 配信の一覧（長期フィード）には約7日分が残る。前回読んだところから先だけを取りに行く
- VPWW54 には、その気象台が受け持つ全区域のいまの状態が毎回入っている
"""
import datetime as dt, json, re, sys, time, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pages
from areas import A

FEED = "https://www.data.jma.go.jp/developer/xml/feed/extra_l.xml"
ROOT = Path(__file__).parent
JST = dt.timezone(dt.timedelta(hours=9))
D = dt.date.fromisoformat
SEC = "気象警報・注意報（一次細分区域等）"
local = lambda e: e.tag.rsplit("}", 1)[-1]
kids = lambda e, n: [c for c in e if local(c) == n]
val = lambda e, n: next((c.text or "" for c in e if local(c) == n), "")


def fetch(url):
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "itsumade-kawakisugi/1.0 (GitHub Actions)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8")
        except Exception as e:
            err = e
            time.sleep(8 * (i + 1))
    raise RuntimeError(f"{url} を取得できない: {err}")


def office(code):
    """区域コードから、電文の名前に付く気象台の番号を出す"""
    if code[:3] == "014":
        return "014030" if code == "014030" else "014100"
    return "460100" if code[:2] == "46" else code[:3] + "000"


def reports(feed):
    """(電文の名前, URL)。古い順"""
    ids = set(re.findall(r"https://www\.data\.jma\.go\.jp/developer/xml/data/(\d{14}_\d+_VPWW54_\d{6})\.xml", feed))
    if len(ids) < 100:
        raise RuntimeError(f"配信の一覧がおかしい（警報・注意報が{len(ids)}件しかない）")
    return sorted(ids)


def parse(text):
    """発表時刻と、{区域コード: 乾燥注意報が出ているか}。訓練や取り消しの電文は None"""
    r = ET.fromstring(text)
    ctl, head, body = (kids(r, n)[0] for n in ("Control", "Head", "Body"))
    if val(ctl, "Status") != "通常" or val(head, "InfoType") == "取消":
        return None
    sec = [w for w in body if local(w) == "Warning" and w.get("type") == SEC]
    if not sec:
        raise RuntimeError("XMLの形が変わった（区域の一覧が見つからない）")
    out = {}
    for item in kids(sec[0], "Item"):
        on = any(val(k, "Code") == "21" and val(k, "Status") != "解除" for k in kids(item, "Kind"))
        for a in (a for x in item if local(x) in ("Area", "Areas") for a in ([x] if local(x) == "Area" else kids(x, "Area"))):
            out[val(a, "Code")] = on
    return dt.datetime.fromisoformat(val(head, "ReportDateTime")).astimezone(JST).date().isoformat(), out


def close(s, end):
    """続いていた注意報が解除された"""
    a = s["cur"]
    n = (D(end) - D(a)).days + 1
    s["h"][str(n)] = s["h"].get(str(n), 0) + 1
    s["top"] = sorted(s["top"] + [[n, a, end]], key=lambda t: (-t[0], t[1]))[:10]
    s["ev"].append([a, end])
    s["cur"] = None


def season(today):
    return f"{today.year if today.month > 6 else today.year - 1}-07-01"


def step(state, feed, get):
    st, seen = state["st"], state["seen"]
    ids = reports(feed)
    if ids[0][:14] > seen:
        raise RuntimeError(f"前回（{seen}）から間が空きすぎて、配信の一覧に抜けがある")
    want = {}
    for k in st:
        want.setdefault(office(k), []).append(k)
    have = {i[-6:] for i in ids}
    if have and len(set(want) - have) > len(want) * .3:
        raise RuntimeError("気象台の番号が合わない: " + " ".join(sorted(set(want) - have)))
    for i in ids:
        if i[:14] <= seen or i[-6:] not in want:
            continue
        got = parse(get(f"https://www.data.jma.go.jp/developer/xml/data/{i}.xml"))
        if not got:
            continue
        day, on = got
        for k in want[i[-6:]]:
            if k not in on:
                raise RuntimeError(f"{i} に {k} の区域がない")
            s = st[k]
            if on[k] and not s["cur"]:
                s["cur"] = day
            elif not on[k] and s["cur"]:
                close(s, day)
    state["seen"] = max(seen, ids[-1][:14])


def build(state, now):
    today = now.date()
    since = min(season(today), (today - dt.timedelta(30)).isoformat())
    out = []
    for k, s in state["st"].items():
        s["ev"] = [e for e in s["ev"] if e[1] >= since]
        if s["ev"]:
            s["last"] = s["ev"][-1][1]
        dry = set()
        for a, b in s["ev"] + ([[s["cur"], today.isoformat()]] if s["cur"] else []):
            d = D(a)
            while d <= D(b):
                dry.add(d.isoformat())
                d += dt.timedelta(1)
        days = [(today - dt.timedelta(i)).isoformat() for i in range(29, -1, -1)]
        out.append(dict(id=k, h=s["h"], top=s["top"], cur=s["cur"], last=s["last"], season=sum(d >= season(today) for d in dry),
                        days=[[d, int(d in dry)] for d in days]))
    return {"today": today.isoformat(), "clock": now.strftime("%H:%M"), "season": season(today), "st": out}


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("},{", "},\n{").replace('},"0', '},\n"0').replace('},"1', '},\n"1'), encoding="utf-8")


if __name__ == "__main__":
    state = json.loads((ROOT / "state.json").read_text(encoding="utf-8"))
    try:
        if "--offline" not in sys.argv:
            step(state, fetch(FEED), lambda u: (time.sleep(.3), fetch(u))[1])
        data = build(state, dt.datetime.now(JST))
        pages.decorate(data)
        pages.write(data)
    except Exception as e:
        sys.exit(f"更新中止（サイトは前回のまま）: {type(e).__name__}: {e}")
    dump(ROOT / "state.json", state)
    dump(ROOT / "public/data.json", data)
    print("OK", data["today"], data["clock"], "続いている区域", sum(bool(s["cur"]) for s in data["st"]))

# -*- coding: utf-8 -*-
"""把「美股晨報」與「每日新聞濃縮」放上網站固定網址。

來源：Hermes cron 的執行紀錄
  ~/.hermes/cron/output/4853741fcfcc/*.md  → 美股晨報
  ~/.hermes/cron/output/c18726bc495b/*.md  → 每日新聞濃縮
輸出：
  <site>/news/us/index.html            （固定網址，永遠是最新一份）
  <site>/news/us/<YYYYMMDD>.html       （單日頁）
  <site>/news/digest/index.html
  <site>/news/digest/<YYYYMMDD>.html
  <site>/news/index.html               （兩邊的入口）

用法：
  python save_news.py --all          # 兩邊都處理（預設，可重跑）
  python save_news.py us             # 只處理美股晨報
  python save_news.py digest --push  # 處理完順便 commit + push
  python save_news.py --all --limit 30
"""
import argparse
import glob
import html
import json
import os
import re
import subprocess
import sys

import broker_news
from news_fx import polish as _polish

SITE = "/home/littler5071/opencode/圖片生成/小R頻道_網站"
OUTPUT = os.path.expanduser("~/.hermes/cron/output")

KINDS = {
    "us": {
        "job": "4853741fcfcc",
        "title": "美股晨報",
        "sub": "上一個美股交易日的四大指數、強弱族群、三件後續消息與對台股的影響",
        "dir": "us",
    },
    "digest": {
        "job": "c18726bc495b",
        "title": "每日新聞濃縮",
        "sub": "台灣與國際新聞濃縮，含關鍵數字",
        "dir": "digest",
    },
}


def response_of(md_path):
    """從 cron 紀錄取出「## Response」之後的正文。"""
    txt = open(md_path, encoding="utf-8", errors="ignore").read()
    m = re.search(r"^## Response\s*$(.*)\Z", txt, re.S | re.M)
    body = (m.group(1) if m else "").strip()
    if not body or body in ("[SILENT]",):
        return None
    if body.startswith("[CRON_FAILURE]"):
        return None
    return body


def date_of(md_path):
    """檔名 2026-10-22_07-01-52.md → 20261022"""
    b = os.path.basename(md_path)
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})_", b)
    return f"{m.group(1)}{m.group(2)}{m.group(3)}" if m else None


def body_dir(kind):
    """導流模式下，全文另存一份（cron 紀錄裡只有標題＋連結時靠它補全文）。"""
    return os.path.join(SITE, "news", ".bodies", kind)


def sidecar_of(kind, d):
    p = os.path.join(body_dir(kind), f"{d}.txt")
    if not os.path.exists(p):
        return None
    try:
        t = open(p, encoding="utf-8").read().strip()
    except Exception:
        return None
    return t or None


def sidecar_items(kind):
    """沒有 cron 紀錄、但已寫入全文的日期。"""
    out = []
    d = body_dir(kind)
    if not os.path.isdir(d):
        return out
    for p in glob.glob(os.path.join(d, "*.txt")):
        k = os.path.basename(p)[:-4]
        if re.fullmatch(r"\d{8}", k):
            t = sidecar_of(kind, k)
            if t:
                out.append((k, t))
    return out


def inline(s):
    s = html.escape(s)
    s = re.sub(r"!\[(.{0,80}?)\]\(([^)\s]+)\)",
               r'<a href="\2" target="_blank" class="mdimgwrap"><img class="mdimg" src="\2" alt="\1" loading="lazy"></a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    s = re.sub(r"\[(.+?)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    return s


SECTION_MARKS = "①②③④⑤⑥⑦⑧⑨⑩"


def _is_section(t):
    """判斷是不是小節標題：圈號開頭、【】包住、或很短又沒有句號的標籤行。"""
    if t[0] in SECTION_MARKS:
        return True
    if t.startswith("【") and "】" in t[:12]:
        return True
    if len(t) <= 14 and not t.endswith(("。", "！", "？", "，")) and not re.match(r"^[\d・•\-]", t):
        return True
    return False


# 只認「指數名稱後面直接接數字」那種純數據行（例：道瓊 52,856.09 ▲0.69%）
# 不能寫成「含 % 就濾掉」——④ 對台股的影響 第一個字就是「費半近 2% …」，會被誤殺
IDX_LINE = re.compile(r"^(道瓊|S&P\s*500|S&P500|那斯達克|費半)\s*[\d,]+")


def to_html(md, strip_indexes=False, first_sections=None):
    """把報告排成「小節 + 條列」——手機上一眼看到分區，不要一整片文字牆。

    strip_indexes=True 時，把「① 四大指數」裡重複的指數數字行濾掉（上面已經有卡片），
    只留下「原因」那類說明。
    """
    blocks, cur = [], {"title": None, "items": []}

    def flush():
        if cur["title"] or cur["items"]:
            blocks.append({"title": cur["title"], "items": list(cur["items"])})
        cur["title"], cur["items"] = None, []

    for line in md.splitlines():
        t = line.strip()
        if not t:
            continue
        t = re.sub(r"^#+\s*", "", t)
        if _is_section(t):
            flush()
            cur["title"] = t
            continue
        line_t = re.sub(r"^[・•\-]\s*", "", t)
        in_idx = bool(cur["title"] and "四大指數" in cur["title"])
        if strip_indexes and in_idx and IDX_LINE.match(line_t):
            continue
        cur["items"].append(line_t)
    flush()

    if first_sections:
        head = [b for b in blocks if b["title"] and any(k in b["title"] for k in first_sections)]
        rest = [b for b in blocks if b not in head]
        blocks = head + rest

    out = []
    for b in blocks:
        out.append('<section class="blk">')
        if b["title"]:
            out.append(f'<h3><span class="dt"></span>{inline(b["title"])}</h3>')
        items = b["items"]
        if items:
            out.append("<ul>")
            for it in items:
                cls = ' class="imgli"' if it.lstrip().startswith("![") else ""
                out.append(f"<li{cls}>{inline(it)}</li>")
            out.append("</ul>")
        out.append("</section>")
    return "\n".join(out)


CSS = """
  .wrap{max-width:820px;margin:0 auto;padding:0 18px 40px}
  h1{font-size:clamp(22px,4vw,30px);line-height:1.35;margin:18px 0 6px}
  .meta{color:var(--soft);font-size:14px;margin-bottom:16px}
  .body{font-size:17px;line-height:1.9;color:var(--ink)}
  .body .blk{border-top:1px solid #e7e0d2;padding:14px 0 4px}
  .body .blk:first-child{border-top:0;padding-top:4px}
  .body h3{font-size:17.5px;margin:0 0 8px;display:flex;align-items:baseline;gap:8px;font-weight:700}
  .body h3 .dt{width:9px;height:9px;border-radius:50%;background:var(--red);flex:none;transform:translateY(-1px)}
  .body ul{margin:0;padding-left:18px}
  .body ul.brk{padding-left:0;list-style:none}
  .body ul.brk li{margin:9px 0;line-height:1.7}
  .body ul.brk a{color:var(--blue);text-decoration:none;border-bottom:1px solid rgba(54,78,112,.28)}
  .body ul.brk a:active{opacity:.7}
  .body ul.brk .src{display:block;font-size:12.5px;color:var(--soft);margin-top:2px}
  .body .brknote{font-size:12.5px;color:var(--soft);line-height:1.7;margin:8px 0 0}
  .body ul li.imgli{list-style:none;padding-left:0;margin:2px 0 6px}
  .body img.mdimg{display:block;width:100%;max-width:640px;height:auto;margin:10px 0;
    border:1px solid #ece6da;border-radius:12px;background:#fff}
  .body ul.brkcard{list-style:none;padding:0;margin:6px 0 0}
  .body ul.brkcard li.brkrow{display:grid;grid-template-columns:1fr auto;gap:4px 10px;align-items:start;
    padding:9px 0;border-bottom:1px dashed #e7e0d2}
  .body ul.brkcard li.brkrow:last-child{border-bottom:0}
  .body ul.brkcard .l b{font-size:15px;letter-spacing:.01em}
  .body ul.brkcard .bk{display:inline-block;margin-left:6px;font-size:11.5px;color:var(--soft)}
  .body ul.brkcard .ac{display:block;font-size:13px;color:#8a5a2b;margin-top:2px}
  .body ul.brkcard .r{text-align:right;white-space:nowrap}
  .body ul.brkcard .tg{display:block;font-size:14.5px;font-weight:700;font-variant-numeric:tabular-nums}
  .body ul.brkcard .r a{display:inline-block;position:relative;margin-top:3px;font-size:12px;color:var(--blue);text-decoration:none;
    border-bottom:1px solid rgba(54,78,112,.3)}
  .body ul.brkcard .r a::after{content:"";position:absolute;left:-10px;right:-2px;top:-12px;bottom:-12px}
  .body li{margin:5px 0;line-height:1.85}
  .body p{font-size:17px;line-height:1.9;margin:8px 0}
  .body .night{background:#fffdf6;border:2px solid var(--line);border-radius:14px;padding:12px 14px;margin:0 0 16px}
  .body .night .big{font-size:19px;margin:2px 0 4px}
  .body .night .up{color:var(--red)} .body .night .dn{color:var(--green)}
  .body .night .dim{font-size:13.5px;color:var(--soft);margin:0}
  .idxgrid{display:grid;grid-template-columns:repeat(2,1fr);gap:10px}
  .idxcard{background:#fffdf6;border:2px solid var(--line);border-radius:14px;padding:10px 12px 6px}
  .idxcard .nm{font-size:13px;color:var(--soft)}
  .idxcard .px{font-size:17px;font-weight:700;margin:1px 0}
  .idxcard .chg{font-size:13.5px;margin-bottom:2px}
  .idxcard .asof{font-size:11.5px;color:var(--soft);margin-top:2px}
  .idxcard .up{color:var(--red)} .idxcard .dn{color:var(--green)}
  .spark{display:block;width:100%;height:auto}
  .spark text{font-family:inherit}
  @media (min-width:640px){ .idxgrid{grid-template-columns:repeat(4,1fr)} }
  .body p.li{padding-left:6px}
  .body h3{font-size:18px;margin:22px 0 6px}
  .body b{color:var(--ink)}
  .body code{background:#f3efe4;padding:1px 5px;border-radius:5px;font-size:15px}
  .arch{margin-top:34px;border-top:2px dashed #d9d1c2;padding-top:14px}
  .arch h3{font-size:16px;color:var(--soft);font-weight:400;margin:0 0 8px}
  .arch a{display:inline-block;position:relative;margin:0 10px 18px 0;font-size:14.5px;color:var(--blue);text-decoration:none;border-bottom:1.5px solid currentColor}
  .arch a::after{content:"";position:absolute;left:-4px;right:-4px;top:-9px;bottom:-9px}
  a.back{display:inline-block;position:relative;margin:14px 0 0;font-size:14.5px;text-decoration:none;color:var(--blue);border-bottom:1.5px solid currentColor}
  a.back::after{content:"";position:absolute;left:-4px;right:-4px;top:-9px;bottom:-9px}
  /* hermes tapit 20261231 */
  @media (max-width:640px){
    .body ul.brk a{position:relative}
    .body ul.brk a::after{content:"";position:absolute;left:-4px;right:-4px;top:-11px;bottom:-11px}
    .arch a{margin:0 10px 24px 0}
    .arch a::after{top:-12px;bottom:-12px}
    a.back::after{top:-12px;bottom:-12px}
  }
"""


NIGHT_SCRIPT = "/home/littler5071/opencode/圖片生成/小R頻道_股市觀察/taifex_night.py"

try:
    from news_cards import (indices_box as _indices_box, digits_box as _digits_box,
                            market_box as _market_box)
except Exception:                     # 沒有就退回不顯示
    def _indices_box():
        return ""
    def _digits_box(_t, _d=None):
        return ""
    def _market_box():
        return ""


def night_box(body_md):
    """台指期夜盤小卡：報告本身沒寫到時，自動抓期交所資料補在最上面。"""
    if "台指期夜盤" in body_md:
        return ""
    try:
        r = subprocess.run(["/home/littler5071/.venvs/video/bin/python", NIGHT_SCRIPT, "--json"],
                           capture_output=True, text=True, timeout=90)
        if r.returncode != 0 or not r.stdout.strip().startswith("{"):
            return ""
        d = json.loads(r.stdout.strip().splitlines()[-1])
        close = f"{d.get('night_close', 0):,.0f}"
        chg = d.get("night_chg_pct", "")
        vol = d.get("night_volume", "")
        vol_s = f"{vol:,}" if isinstance(vol, int) else str(vol)
        cls = "up" if str(chg).strip().startswith("-") is False else "dn"
        return (f'<section class="blk night"><h3><span class="dt"></span>台指期夜盤</h3>'
                f'<p class="big"><b>{close}</b> <span class="{cls}">{html.escape(str(chg))}</span>'
                f'　成交量 {html.escape(vol_s)} 口</p>'
                f'<p class="dim">近月合約 {html.escape(str(d.get("contract", "")))}｜'
                f'夜盤 15:00→隔日 05:00，歸屬交易日 {html.escape(str(d.get("date", "")))}</p></section>')
    except Exception:
        if os.environ.get("SAVE_NEWS_DEBUG"):
            import traceback
            traceback.print_exc()
        return ""


def nav_tags():
    """沿用全站現用的 nav.css／nav.js 版本化標籤（沒有就退回無版本）。"""
    try:
        head = open(os.path.join(SITE, "index.html"), encoding="utf-8").read()
        css = re.search(r'<link rel="stylesheet" href="[^"]*nav\.css[^"]*">', head)
        js = re.search(r'<script defer src="[^"]*nav\.js[^"]*"></script>', head)
        out = []
        if css:
            out.append(css.group(0).replace('href="', 'href="/').replace('href="//', 'href="/'))
        if js:
            out.append(js.group(0).replace('src="', 'src="/').replace('src="//', 'src="/'))
        if out:
            return "\n".join(out)
    except Exception:
        pass
    return '<link rel="stylesheet" href="/nav.css">\n<script defer src="/nav.js"></script>'


def page(title, heading, meta, body_html, archive, canonical):
    links = "".join(f'<a href="{d}.html">{d[:4]}/{d[4:6]}/{d[6:]}</a>' for d in archive)
    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}｜小R頻道</title>
<link rel="stylesheet" href="/css/index.css">
{nav_tags()}
<style>{CSS}</style>
<link rel="canonical" href="{canonical}">
</head>
<body>
<div class="wrap">
<h1>{html.escape(heading)}</h1>
<div class="meta">{html.escape(meta)}</div>
<div class="body">
{body_html}
</div>
<div class="arch">
<h3>歷期</h3>
{links}
</div>
<a class="back" href="/news/">← 回新聞首頁</a>
</div>
</body>
</html>
"""


def collect(kind, limit):
    cfg = KINDS[kind]
    files = sorted(glob.glob(os.path.join(OUTPUT, cfg["job"], "*.md")))
    bodies = {}
    for f in reversed(files):
        d = date_of(f)
        if not d or d in bodies:
            continue
        body = response_of(f)
        if not body:
            continue
        side = sidecar_of(kind, d)
        # cron 紀錄只有「標題＋連結」的導流版時，全文以 sidecar 為準
        if side and len(side) > len(body):
            body = side
        bodies[d] = body
    for d, body in sidecar_items(kind):
        if d not in bodies:
            bodies[d] = body
    return sorted(bodies.items(), key=lambda x: x[0], reverse=True)[:limit]


def build(kind, limit):
    cfg = KINDS[kind]
    items = collect(kind, limit)
    if not items:
        print(f"[{kind}] 沒有可用的報告")
        return False
    outdir = os.path.join(SITE, "news", cfg["dir"])
    os.makedirs(outdir, exist_ok=True)
    dates = [d for d, _ in items]
    for d, body in items:
        ymd = f"{d[:4]}/{d[4:6]}/{d[6:]}"
        mid = ""
        if kind == "us":
            extra = (_indices_box() + night_box(body)) if d == items[0][0] else ""
            inner = to_html(body, strip_indexes=bool(extra))
        else:
            extra = _market_box() if d == items[0][0] else ""
            inner = to_html(body, first_sections=["【數字】"])
            if d == items[0][0]:
                try:
                    mid = broker_news.section_html()   # 放在正文之前
                except Exception as e:  # noqa: BLE001
                    print(f"[digest] 外資區塊略過：{type(e).__name__}: {e}")
        html_doc = page(f"{cfg['title']} {ymd}", f"{cfg['title']} {ymd}", cfg["sub"],
                        extra + mid + inner, dates,
                        f"https://littler5071.github.io/news/{cfg['dir']}/{d}.html")
        open(os.path.join(outdir, f"{d}.html"), "w", encoding="utf-8").write(_polish(html_doc))
    latest_date, latest_body = items[0]
    ymd = f"{latest_date[:4]}/{latest_date[4:6]}/{latest_date[6:]}"
    mid = ""
    if kind == "us":
        extra = _indices_box() + night_box(latest_body)
        inner = to_html(latest_body, strip_indexes=bool(extra))
    else:
        extra = _market_box()
        inner = to_html(latest_body, first_sections=["【數字】"])
        try:
            mid = broker_news.section_html()           # 放在正文之前
        except Exception as e:  # noqa: BLE001
            print(f"[digest] 外資區塊略過：{type(e).__name__}: {e}")
    html_doc = page(f"{cfg['title']}｜最新", f"{cfg['title']} {ymd}", cfg["sub"],
                    extra + mid + inner, dates,
                    f"https://littler5071.github.io/news/{cfg['dir']}/")
    open(os.path.join(outdir, "index.html"), "w", encoding="utf-8").write(_polish(html_doc))
    print(f"[{kind}] 產出 {len(items)} 期，最新 {latest_date}")
    return True


def build_hub():
    cards = []
    for kind, cfg in KINDS.items():
        items = collect(kind, 1)
        latest = items[0][0] if items else None
        when = f"{latest[:4]}/{latest[4:6]}/{latest[6:]}" if latest else "尚無資料"
        cards.append(f"""<div class="card">
  <h2>{html.escape(cfg['title'])}</h2>
  <p class="dim">{html.escape(cfg['sub'])}</p>
  <p class="dim">最新：{when}</p>
  <a class="btn" href="/news/{cfg['dir']}/">看最新 →</a>
</div>""")
    doc = f"""<!DOCTYPE html>
<html lang="zh-Hant"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>新聞與晨報｜小R頻道</title>
<link rel="stylesheet" href="/css/index.css">
{nav_tags()}
<style>
 .wrap{{max-width:900px;margin:0 auto;padding:0 18px 40px}}
 .card{{background:#fffdf6;border:2px solid var(--line);border-radius:16px;padding:16px 18px;margin:14px 0}}
 .card h2{{font-size:20px;margin:0 0 4px}}
 .dim{{color:var(--soft);font-size:14px;margin:4px 0}}
 .btn{{display:inline-block;margin-top:8px;font-size:15px;color:var(--blue);text-decoration:none;border-bottom:1.5px solid currentColor}}
 @media (max-width:640px){{.btn{{position:relative}}.btn::after{{content:"";position:absolute;left:-4px;right:-4px;top:-12px;bottom:-12px}}}}
</style></head><body><div class="wrap">
<h1>新聞與晨報</h1>
<p class="dim">固定網址，每天更新；舊的留在底下「歷期」。</p>
{''.join(cards)}
</div></body></html>"""
    os.makedirs(os.path.join(SITE, "news"), exist_ok=True)
    open(os.path.join(SITE, "news", "index.html"), "w", encoding="utf-8").write(doc)
    print("[hub] news/index.html")


def push():
    cmds = [
        ["git", "add", "-A"],
        ["git", "-c", "user.name=littler5071", "-c", "user.email=little.r5071@gmail.com",
         "commit", "-q", "-m", "新聞：更新美股晨報／每日新聞濃縮頁"],
        ["git", "push", "-q", "origin", "main"],
    ]
    for c in cmds:
        r = subprocess.run(c, cwd=SITE, capture_output=True, text=True)
        if r.returncode != 0 and "無變更" not in (r.stdout + r.stderr):
            print("git:", c[0], r.returncode, (r.stderr or r.stdout)[:200])
    print("已推送")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", nargs="?", default="all", choices=["all", "us", "digest"])
    ap.add_argument("--limit", type=int, default=30)
    ap.add_argument("--push", action="store_true")
    args = ap.parse_args()
    kinds = list(KINDS) if args.kind == "all" else [args.kind]
    ok = False
    for k in kinds:
        ok = build(k, args.limit) or ok
    build_hub()
    # 收尾：補回 SEO／選單／瀏覽次數區塊。save_news 的樣板沒有這些，
    # 每天 07:25 重建 index 頁時會把它們洗掉，晚上收盤流程又補回來 → 每天假 diff。
    # 2026-11-26 修：產完就地補，順序固定，隔天重建後結果相同。
    for script in ("add_seo_tags.py", "add_site_nav.py"):
        r = subprocess.run([sys.executable, script, "--only", "news"], cwd=SITE,
                           capture_output=True, text=True)
        if r.returncode != 0:
            print(f"[{script}] 失敗：{(r.stderr or r.stdout)[:200]}")
    if args.push:
        push()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

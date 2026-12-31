# -*- coding: utf-8 -*-
"""維護網站每頁的「共用區塊」標籤（可重複執行、且必須冪等）。

★ 2026-10-07 起導覽列改成模組化：
    選單的「項目」在 nav.js、「長相」在 nav.css（都在網站根目錄）。
    本腳本**不再把選單寫進頁面**，只確認每頁都有：
      <link rel="stylesheet" href="{base}/nav.css?v=…">
      <script defer src="{base}/nav.js?v=…"></script>
    好處：改選單只改 nav.js 一個檔，不必重生 63 頁；
    　　「現在在哪一區」改由網址自動判斷，不再有逐頁寫死判斷造成的亮錯位置
    　　（舊版 /ai/ 子頁就是因此亮成「小R頻道」）。

仍由本腳本注入（這些是「每頁不同」的資料，不是共用邏輯）：
    · counter.js 的 script 標籤（版本碼＝檔案內容雜湊）
    · <div class="viewsline">瀏覽次數 …</div>（含上次統計的 fallback 數字）
    · 上面那塊 viewsline 的 CSS

★ 三個實測踩到的坑：
  1. StatiCrypt 加密頁一律跳過。它們的 <style> 裡本來就有一份舊 nav CSS，
     非貪婪正則會從那一份一路吃到 hermesviews，把中間頁面自己的 CSS 一起吃掉（-110 行）。
  2. **必須冪等**：清舊樣式的正則要把「尾端換行」也吃掉（TAIL + \n?），
     替換字串用空字串。否則每跑一次就多留一個空行，跑三次檔案就多三行。
  3. 量測移除行數當安全閥：正常一頁只移除「一份 nav CSS ＋ viewsline CSS」≈ 27 行，
     超過上限就整頁不動，避免正則吃錯時靜默毀掉頁面。

用法：python add_site_nav.py [網站根目錄]
"""
import glob
import hashlib
import json
import os
import re
import sys

_args = [a for i, a in enumerate(sys.argv[1:])
         if a != "--only" and (i == 0 or sys.argv[1:][i - 1] != "--only")]
ONLY = ""
if "--only" in sys.argv:
    ONLY = sys.argv[sys.argv.index("--only") + 1].strip("/") + "/"
SITE = _args[0] if _args else "/home/littler5071/opencode/圖片生成/小R頻道_網站"
SKIP = {
    "ai/hdd-ai/index.html", "private/demo/index.html",
    "tarot/index.html", "tarot/cards/index.html",   # 塔羅深色子站：不掛米白站台選單
    "lottery/index.html",   # 抽獎控制台：使用者交付版沒有站台選單，每日全站注入要排除
    "ai/myriakin-2026-12/index.html",  # 單篇文章：指定不掛站台選單與計數器
}
MAX_REMOVED_LINES = 60


def asset_ver(name):
    """用檔案內容雜湊當版本碼：檔案一改，所有頁面的 src 都會變 → 不會被瀏覽器快取卡住。"""
    p = os.path.join(SITE, name)
    return hashlib.md5(open(p, "rb").read()).hexdigest()[:8] if os.path.exists(p) else "1"


VIEWS_CSS = """  /* hermesviews（瀏覽次數） */
  .viewsline{max-width:1000px;margin:30px auto 0;padding:16px 18px 30px;text-align:center;
        border-top:2px dashed #d9d1c2;font-size:13px;color:#6d665f}
  .viewsline .vnum{color:#364e70}
  .viewsline .vnum.vnum-on{color:#b03a2e}
  .viewsline .vnum.vnum-off{color:#6d665f}
"""
# 清掉先前注入的樣式（含舊版寫死的 nav CSS）。只刪到注入區塊自己的最後一行，
# 不能寫成「刪到 </style> 之前」——產生器會在注入樣式之後追加自己的 CSS，那樣會把頁面樣式全刪掉。
# 尾端的 \n? 一定要吃：否則每次執行都會多留一個空行（不冪等）。
_TAIL = re.escape(VIEWS_CSS.rstrip().splitlines()[-1].strip())
# 色值也算雜湊的一部分會讓「改了顏色卻清不掉舊區塊」：舊頁的尾巴還是舊色，_TAIL 比對不到
# → n_css=0、`.viewsline{` 還在 → 新樣式不注入（只換了 nav.css?v=，頁面顏色沒變）。
# 所以尾巴用「哪一列」認，不用字面值認。
_TAIL_RE = re.compile(r"\.viewsline \.vnum\.vnum-off\{color:#[0-9a-fA-F]{3,6}\}").pattern
OLD_CSS_RE = re.compile(r"[ \t]*/\* hermes(?:nav|views)[^\n]*\n?.*?" + _TAIL_RE + r"\n?", re.S)

SNAP = {}
_snapfile = os.path.join(SITE, "views_snapshot.json")
if os.path.exists(_snapfile):
    try:
        SNAP = json.load(open(_snapfile, encoding="utf-8")).get("pages", {})
    except Exception:
        SNAP = {}


def views_html(rel):
    n = SNAP.get(rel)
    # n = 0 也要寫進 fallback：沒有這個屬性時，服務一失敗 counter.js 會把整行收起來，
    # 使用者就會回報「這頁少了瀏覽數統計」。SNAP 裡沒這一頁（None）才留空。
    fb = f' data-views-fallback="{n}"' if n is not None else ""
    return f'<div class="viewsline">瀏覽次數 <span class="vnum"{fb} data-views>—</span></div>'


def strip_old(html):
    """移除先前注入的選單（含舊版靜態 nav）、viewsline、counter.js／nav.js／nav.css 與它們的樣式。"""
    html = re.sub(r"[ \t]*(?:<!-- hermesnav -->\s*)?<nav class=\"hnav\">.*?</nav>\n?", "", html, flags=re.S)
    html = re.sub(r"[ \t]*<div class=\"viewsline\">.*?</div>\n?", "", html, flags=re.S)
    html = re.sub(r"[ \t]*<script[^>]*(?:counter|nav)\.js[^>]*></script>\n?", "", html)
    html = re.sub(r"[ \t]*<link[^>]*nav\.css[^>]*>\n?", "", html)
    stripped = OLD_CSS_RE.sub("", html)
    n = (sum(1 for l in html.splitlines() if l.strip())
         - sum(1 for l in stripped.splitlines() if l.strip()))
    return (stripped if n <= MAX_REMOVED_LINES else html), n


def inject(path):
    rel_file = os.path.relpath(path, SITE).replace("\\", "/")
    if rel_file in SKIP:
        return "skip（排除站台層注入，不動）"
    if rel_file.endswith("-jia/index.html"):
        return "skip（-jia 必須與 latest 位元相同，18:40 排程驗 md5）"

    html = open(path, encoding="utf-8").read()
    orig = html
    html, n_css = strip_old(html)

    rel = os.path.relpath(os.path.dirname(path), SITE).replace("\\", "/")
    depth = 0 if rel == "." else rel.count("/") + 1
    base = "." if depth == 0 else "/".join([".."] * depth)

    head_tags = (
        f'<link rel="stylesheet" href="{base}/nav.css?v={asset_ver("nav.css")}">\n'
        f'<script defer src="{base}/nav.js?v={asset_ver("nav.js")}"></script>\n'
        f'<script defer src="{base}/counter.js?v={asset_ver("counter.js")}"></script>\n'
    )
    if "</head>" in html:
        html = html.replace("</head>", head_tags + "</head>", 1)
    else:
        html = head_tags + html

    _own_css = html.split("</style>", 1)[0] if "</style>" in html else html
    if ".viewsline{" not in _own_css:
        if "</style>" in html:
            html = html.replace("</style>", VIEWS_CSS + "</style>", 1)
        elif "</head>" in html:
            # 只用外部 CSS 的頁面（例如 lottery）沒有 <style>，瀏覽次數會變成沒樣式的裸字
            html = html.replace("</head>", "<style>" + chr(10) + VIEWS_CSS + "</style>" + chr(10) + "</head>", 1)

    if "</body>" in html:
        html = html.replace("</body>", views_html(rel) + chr(10) + "</body>", 1)
    else:
        html += chr(10) + views_html(rel)

    if html == orig:
        return "unchanged"
    open(path, "w", encoding="utf-8", newline="\n").write(html)
    return "ok（移除舊樣式 %d 行）" % n_css


def sync_news_ver(path):
    """新聞日頁（news/<kind>/<YYYYMMDD>.html，非 index.html）只同步 nav 版本碼。

    這些日頁不是 index.html，全站 inject 不會掃到；版本碼留在舊雜湊時，
    瀏覽器會繼續吃快取的舊 nav.css（少了 focus-visible／對比修正）。
    只換 ?v=，不碰頁面其它內容（行情數字與內文維持原樣）。
    """
    html = open(path, encoding="utf-8").read()
    orig = html
    html = re.sub(r'(nav\.css\?v=)[0-9a-f]+', lambda m: m.group(1) + asset_ver("nav.css"), html)
    html = re.sub(r'(nav\.js\?v=)[0-9a-f]+', lambda m: m.group(1) + asset_ver("nav.js"), html)
    if html == orig:
        return "unchanged"
    open(path, "w", encoding="utf-8", newline="\n").write(html)
    return "ok（同步 nav 版本碼）"


def main():
    pages = sorted(p for p in glob.glob(os.path.join(SITE, "**", "index.html"), recursive=True)
                   if ".git" not in p)
    news_days = sorted(p for p in glob.glob(os.path.join(SITE, "news", "*", "*.html"))
                       if not p.endswith("/index.html"))
    for p, fn in [(p, inject) for p in pages] + [(p, sync_news_ver) for p in news_days]:
        rel = os.path.relpath(p, SITE).replace("\\", "/")
        if ONLY and not rel.startswith(ONLY):
            continue
        print(rel, "→", fn(p))
    print(f"共 {len(pages)} 頁＋{len(news_days)} 新聞日頁")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# 新聞「每日文章頁」(news/us|news/digest/YYYYMMDD.html) 的 SEO 收尾。
# add_seo_tags.py 的 pages() 只收 index.html，所以 70 篇文章頁一直是 0 組 SEO 區塊
# （沒有 canonical／description／og／JSON-LD，分享出去沒有卡片）。
# 這支只處理日期檔名、可重複執行（已有 hermes-seo 就跳過）、不碰 sitemap。
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import add_seo_tags as S  # noqa: E402

DRY = "--dry" in sys.argv
n_scan = 0
n_add = 0

for sub in ("news/us", "news/digest"):
    for p in sorted(glob.glob(os.path.join(S.SITE_DIR, sub, "*.html"))):
        name = os.path.basename(p)
        if not re.match(r"^[0-9]{8}\.html$", name):
            continue
        src = open(p, encoding="utf-8", errors="replace").read()
        if "<head>" not in src or "</head>" not in src:
            continue
        n_scan += 1
        if S.START in src:
            continue
        rel = os.path.relpath(p, S.SITE_DIR).replace(os.sep, "/")
        url = S.BASE + "/" + rel
        m = S.TITLE_RE.search(src)
        title = m.group(1).strip() if m else S.BRAND
        d = S.DESC_RE.search(src)
        if d:
            desc = d.group(1).strip()
        elif rel.startswith("news/digest"):
            desc = "每日新聞濃縮：台灣與國際重點新聞、外資評等與目標價整理，附原文連結。"
        else:
            desc = "美股晨報：前一晚美股四大指數、科技股與盤後重點整理。"
        if m and S.BRAND not in title:
            title = title + "｜" + S.BRAND
            src = src[: m.start()] + "<title>%s</title>" % title + src[m.end():]
        blk = S.seo_block(title, desc, url) + "\n"
        navm = re.search(r"[ \t]*<link[^>]*nav\.css[^>]*>\n", src)
        if navm:
            src = src[: navm.start()] + blk + src[navm.start():]
        else:
            src = src.replace("</head>", blk + "</head>", 1)
        n_add += 1
        if not DRY:
            with open(p, "w", encoding="utf-8") as f:
                f.write(src)

print("文章頁掃描 %d、補 SEO %d%s" % (n_scan, n_add, "（dry run）" if DRY else ""))

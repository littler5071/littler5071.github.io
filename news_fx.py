"""新聞濃縮頁後處理：匯率併入市場走勢、走勢卡加 Yahoo 連結。

在 save_news.py 寫檔前呼叫 polish(html)。
"""

import re

SYM = {
    "台股加權": "^TWII", "那斯達克": "^IXIC", "費半": "^SOX",
    "黃金": "GC=F", "石油": "CL=F", "美元兌台幣": "TWD=X",
    "道瓊": "^DJI", "S&P 500": "^GSPC", "日經 225": "^N225",
    "恒生指數": "^HSI", "上證指數": "000001.SS", "韓國 KOSPI": "^KS11",
    "布蘭特原油": "BZ=F", "比特幣": "BTC-USD", "美 10 年殖利率": "^TNX",
}

CSS_EXTRA = ("  .fxh{font-size:15px;margin:16px 0 6px;color:#6f675d;font-weight:700}\n"
             "  a.idxcard{display:block;text-decoration:none;color:inherit}\n"
             "  a.idxcard:hover .nm{color:#c2452d}\n"
             "  .fxcard{grid-column:1/-1;padding:12px 14px}\n"
             "  .fxcard ul{margin:4px 0 0;padding-left:20px}\n"
             "  .fxcard li{font-size:13.5px;line-height:1.7}\n"
             "  .fxcard img.mdimg{margin-top:6px}\n")


def yahoo(sym):
    return "https://finance.yahoo.com/quote/" + sym.replace("^", "%5E") + "/"


def wrap_cards(h):
    out, i, n = [], 0, 0
    key = '<div class="idxcard">'
    while True:
        j = h.find(key, i)
        if j < 0:
            out.append(h[i:])
            break
        depth, k = 0, j
        while k < len(h):
            if h.startswith("<div", k):
                depth += 1
                k += 4
                continue
            if h.startswith("</div>", k):
                depth -= 1
                k += 6
                if depth == 0:
                    break
                continue
            k += 1
        block = h[j:k]
        m = re.search(r'<div class="nm">([^<]+)</div>', block)
        name = m.group(1) if m else ""
        sym = SYM.get(name)
        out.append(h[i:j])
        if sym:
            inner = block[len(key):-len("</div>")]
            out.append(f'<a class="idxcard" href="{yahoo(sym)}" target="_blank" '
                       f'rel="noopener" title="Yahoo Finance：{name}">{inner}</a>')
            n += 1
        else:
            out.append(block)
        i = k
    return "".join(out), n


def move_fx(h):
    m = re.search(r'<section class="blk">\s*<h3><span class="dt"></span>【匯率】</h3>.*?</section>', h, re.S)
    if not m:
        return h, False
    fx = m.group(0)
    h = h[:m.start()] + h[m.end():]
    inner = fx.replace('<section class="blk">', "", 1).rsplit("</section>", 1)[0]
    inner = inner.replace('<h3><span class="dt"></span>【匯率】</h3>',
                          '<div class="nm">匯率・日幣兌台幣</div>')
    fxcard = '<div class="idxcard fxcard">' + inner + '</div>'
    ms = re.search(r'<section class="blk idxsec">.*?</section>', h, re.S)
    if not ms:
        return h, False
    sec = ms.group(0)
    marker = '<div class="idxgrid">'
    pos = sec.find(marker)
    if pos < 0:
        return h, False
    pos += len(marker)
    sec = sec[:pos] + fxcard + sec[pos:]
    return h[:ms.start()] + sec + h[ms.end():], True


def polish(h):
    h, _ = wrap_cards(h)
    h, moved = move_fx(h)
    if moved and ".fxcard{" not in h:
        h = h.replace("</style>", CSS_EXTRA + "</style>", 1)
    return h

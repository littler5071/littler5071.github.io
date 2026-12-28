# -*- coding: utf-8 -*-
"""自動產生分類頁的「全部集數」清單（可重複執行）。

- `stock/index.html`：掃描 stock/<YYYYMMDD>/index.html，抽出日期、加權指數與漲跌、市場廣度、
  五項全滿足名單，產生「日期｜重點｜連結」表格（最新在上），並把最新兩天做成卡片。
- `toeic/index.html`：掃描 toeic/*/index.html，列出題組（Part、標題、一句說明、連結）。

用法：python build_category_indexes.py [網站根目錄]
"""
import os, re, sys, glob, html

SITE = sys.argv[1] if len(sys.argv) > 1 else "/home/littler5071/opencode/圖片生成/小R頻道_網站"

HEAD = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="../css/index.css">
<style>
  h2{{font-size:clamp(19px,3.2vw,25px);margin:38px 0 10px;display:flex;align-items:center;gap:10px}}
  td a:hover{{color:var(--red);border-color:var(--red)}}
</style>
</head>
<body>
<div class="wrap">
"""

FOOT = """
  <footer>
    小R頻道 · {cat} ｜ <a href="https://www.youtube.com/channel/UCl-5q4SoIybOvibMN1kRpsw">youtube.com/@小R-c4q</a>
  </footer>
</div>
</body>
</html>
"""


def txt(h):
    return html.unescape(re.sub(r"<[^>]+>", "", h)).strip()


def sync_homepage(days, icards_by_day, idx_by_day):
    """把首頁「股市觀察」區塊的最新卡片換成今天的內容（只動標記之間的區塊）。"""
    idxf = os.path.join(SITE, "index.html")
    if not os.path.exists(idxf):
        return
    h = open(idxf, encoding="utf-8").read()
    if "stock-cards:start" not in h or "stock-cards:end" not in h:
        return
    NL = chr(10)
    blocks = []
    for i, d in enumerate(days[:2]):
        tw = f"{d[:4]}/{d[4:6]}/{d[6:]}"
        idx, chg, _focus = idx_by_day.get(d, ('-', '', ''))
        tag = '<span class="tag new">最新</span>' if i == 0 else '<span class="tag live">已上線</span>'
        blocks.append(NL + '    <div class="card">' + NL
                      + '      ' + tag + NL
                      + '      <h3>' + tw + ' 收盤後觀察：' + idx + '　' + chg + '</h3>' + NL
                      + '      <p>五項條件全滿足、各項條件檔數、逐檔 K 線圖與線型說明；另有「好／不好條件最多」兩個排行榜。</p>' + NL
                      + '      <a class="btn" href="stock/' + d + '/">逐檔 K 線圖與線型分析（50 檔）→</a>' + NL
                      + '    </div>')
        # 分類頁的盤中卡片用相對連結（20260915-intraday/），搬到首頁要補 stock/ 前綴
        blocks.extend(re.sub(r'href="(' + d + r'[^"]*)/"',
                             lambda m: 'href="stock/' + m.group(1) + '/"', c)
                      for c in icards_by_day.get(d, []))
    inner = NL.join(blocks)
    new = re.sub(r"(?s)<!-- stock-cards:start[^>]*-->.*?<!-- stock-cards:end -->",
                 "<!-- stock-cards:start（由 build_category_indexes.py 自動更新） -->" + inner + NL + "    <!-- stock-cards:end -->", h)
    open(idxf, "w", encoding="utf-8").write(new)
    print('首頁自動更新:', len(days[:2]), '天 +', sum(len(v) for v in icards_by_day.values()), '盤中')


def build_stock():
    """從每日頁面抽出摘要，產生股市觀察分類頁。"""
    rows, cards = [], []
    days = sorted([os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(SITE, "stock", "*", "index.html"))
                   if re.fullmatch(r"\d{8}", os.path.basename(os.path.dirname(p)))], reverse=True)
    for i, d in enumerate(days):
        h = open(os.path.join(SITE, "stock", d, "index.html"), encoding="utf-8").read()
        date_tw = f"{d[:4]}/{d[4:6]}/{d[6:]}"
        big = re.search(r'<div class="big[^"]*">([^<]+)</div>\s*<div>加權指數\s*([^<]*)</div>', h)
        idx = txt(big.group(1)) if big else "-"
        chg = txt(big.group(2)) if big else ""
        bd = re.search(r'<div class="big">([^<]+)</div><div>上市個股上漲／下跌家數</div>', h)
        breadth = txt(bd.group(1)) if bd else "-"
        five = re.search(r"<strong>五項全滿足</strong>([^<]*(?:<[^>]+>[^<]*)*?)<br>", h)
        five_txt = txt(five.group(1)).lstrip("：: ") if five else ""
        scope = re.search(r'<div class="sub">([^<]+)</div>', h)
        scope_txt = txt(scope.group(1)) if scope else ""
        cond = re.search(r"<strong>條件統計</strong>：(.*?)<br>", h)
        cond_txt = txt(cond.group(1))[:90] + "…" if cond else ""
        focus = five_txt.split("；")[0][:70] if five_txt else ""
        rows.append((date_tw, f"{idx}　{chg}", breadth, focus, d, scope_txt, cond_txt))
        if i < 2:
            cards.append(f"""  <div class="card">
    <span class="tag">{'最新' if i == 0 else '已上線'}</span>
    <h3>{date_tw} 收盤後觀察：{idx}　{chg}</h3>
    <p>上市個股上漲／下跌 {breadth}；{focus}。</p>
    <a class="btn" href="{d}/">逐檔 K 線圖與線型分析 →</a>
  </div>""")
    # 盤中觀察（目錄名為 <日期>-intraday）→ 依日期分組，要跟同一天的收盤頁排在一起
    intr = sorted([os.path.basename(os.path.dirname(p)) for p in
                   glob.glob(os.path.join(SITE, "stock", "*-intraday", "index.html"))
                   # 固定網址目錄（latest-intraday）不是日期頁，排掉才不會出現「late/st/-i」這種假日期
                   if re.fullmatch(r"\d{8}-intraday", os.path.basename(os.path.dirname(p)))], reverse=True)
    icards_by_day, irows_by_day = {}, {}
    for d in intr:
        h = open(os.path.join(SITE, "stock", d, "index.html"), encoding="utf-8").read()
        day = d[:8]
        label = f"{d[:4]}/{d[4:6]}/{d[6:8]}"
        sub = re.search(r'<div class="sub">([^<]+)</div>', h)
        sub_txt = txt(sub.group(1)) if sub else ""
        snap = re.search(r"(\d{2}:\d{2}) 即時快照", sub_txt)
        snap_t = snap.group(1) if snap else ""
        big = re.search(r'<div class="big[^"]*">([^<]+)</div>\s*<div>加權指數\s*([^<]*)</div>', h)
        idx = txt(big.group(1)) if big else "-"
        chg = txt(big.group(2)) if big else ""
        bd = re.search(r'<div class="big">(\d+) / (\d+)</div><div>候選池', h)
        breadth = f"{bd.group(1)} / {bd.group(2)}" if bd else "-"
        icards_by_day.setdefault(day, []).append(
            '<div class="card"><span class="tag" style="color:#8a6d1f">盤中快照</span>'
            '<h3>' + label + ' ' + snap_t + ' 盤中觀察：' + idx + '　' + chg + '</h3>'
            '<p>候選池內上漲／下跌 ' + breadth + '；當日盤中成交金額前 50 檔（上市 35＋上櫃 15）。'
            '<strong>盤中是快照、不是收盤定案。</strong></p>'
            '<a class="btn" href="' + d + '/">盤中逐檔快照 →</a></div>')
        irows_by_day.setdefault(day, []).append(
            '    <tr><td class="d subd">↳ 盤中快照<span class="monly">（' + label + '）</span></td>'
            '<td data-label="加權指數">' + idx + '　' + chg + '（' + snap_t + '）</td>'
            '<td data-label="候選池"><span class="dword">候選池 </span>' + breadth + '</td>'
            '<td><a href="' + d + '/">盤中逐檔快照 →</a></td></tr>')

    # 建立「日期 → 卡片」對應（同一天：收盤卡在前、盤中快照在後），再依日期「新 → 舊」排出，
    # 這樣「只有盤中、還沒有收盤頁」的當天（例如排程剛跑完的今天）也會排在最上面。
    by_day = {}
    for i, r in enumerate(rows):
        if i < 2:                                   # 只為最新兩天做收盤卡片
            by_day.setdefault(r[4], []).append(cards[i])
    for day, cs in icards_by_day.items():
        by_day.setdefault(day, []).extend(cs)
    cards_ordered = []
    for day in sorted(by_day.keys(), reverse=True):
        cards_ordered.extend(by_day[day])

    def _drow(r):
        return (f'    <tr><td class="d">{r[0]}</td><td data-label="加權指數">{r[1]}</td>'
                f'<td data-label="五項全滿足">{r[3] or "—"}</td>'
                f'<td><a href="{r[4]}/">逐檔分析 →</a></td></tr>')

    table = chr(10).join([x for r in rows for x in ([_drow(r)] + irows_by_day.get(r[4], []))])
    idx_by_day = {}
    for r in rows:
        parts = r[1].split("　")
        idx_by_day[r[4]] = (parts[0], parts[1] if len(parts) > 1 else "", r[3])
    # 首頁改由 build_homepage.py 產生（見檔尾 __main__）

    body = HEAD.format(title="股市觀察｜小R頻道",
                       desc="小R頻道的股市觀察：每個交易日成交金額上市前 35 名與上櫃前 15 名的技術線型逐檔分析，只用公開資料。")
    body += """  <header>
    <h1>股市觀察</h1>
    <div class="sub">公開資料的觀察與記錄・不構成投資建議</div>
    <hr class="rule">
      <p class="lead">
      每個交易日把成交金額前段班的個股逐檔做技術面觀察（上市前 35 名 ＋ 上櫃前 15 名），
      只用證交所、櫃買中心與 Yahoo 股市的公開資料。<br>
      <b>第一次來</b>建議先看〈方法必讀〉：那是一整套判讀流程與進場檢核表；
      要追蹤某一天，直接從下面的觀察紀錄挑日期。這裡只做觀察與記錄，不預測、不報牌，也不構成投資建議。
    </p>
</header>
  <h2><span class="dot"></span>方法必讀</h2>
  <div class="card">
    <span class="tag">攻略</span>
    <h3>飆股在線等的技術分析邏輯：一套可以照著做的流程</h3>
    <p>趨勢（頭頭高、底底高）→ 位置（只有兩個買點）→ 均線與葛蘭碧八法 → 支撐壓力與切線 → 型態與目標價 → 量價 → 指標 → 出場停利，附自製技術圖與進場檢核表。</p>
    <a class="btn" href="logic/">看完整方法整理 →</a>
  </div>
  <div class="card">
    <span class="tag">回測</span>
    <h3>訊號回測：正向 vs 反向對照（30 個訊號、2 年、99 萬筆日 K）</h3>
    <p>把 30 個技術訊號放進 2 年歷史，多頭與空頭分開算，每個訊號都比「有出現」與「沒出現」兩組的後 20 日報酬。結論：只有 4 個訊號兩期都正、6 個兩期都負（其中「底部進貨量」是反指標）。附可排序的互動表格。</p>
    <a class="btn" href="backtest/">看完整數字 →</a>
  </div>
  <div class="card">
    <span class="tag">回測</span>
    <h3>16 條評分條件回測：多頭有效的，空頭期間全部反向</h3>
    <p>每日評分與條件追蹤實際在用的 8 條好條件、8 條壞條件，458 個交易日、829,492 筆日 K 的多空分段回測。多頭期間突破頸線差距 +2.09%（t=12.2），同一組條件在空頭期間變成 −0.88% ~ −2.08%；「相對大盤強」三個期限都等於 0，「量增下跌」其實不是壞條件。</p>
    <a class="btn" href="backtest16/">看完整數字 →</a>
  </div>
  <div class="card">
    <span class="tag">追蹤</span>
    <h3>條件追蹤：好條件最多 vs 對照組，後續 5 個交易日</h3>
    <p>每個交易日記錄「好條件最多」前 10 檔，並用「不好條件最多」前 10 檔當對照組，追蹤它們之後 5 個交易日的平均累積報酬與勝率；另附<b>每日逐檔分析文章</b>（逐檔寫出符合哪幾項條件與當日收盤、量價、籌碼）。只看正向不算證明，差距不顯著就照實說是雜訊。</p>
    <a class="btn" href="tracker/">看追蹤表與每日逐檔分析 →</a>
  </div>
  <h2><span class="dot"></span>每日觀察紀錄</h2>
""" + "\n".join(cards_ordered) + f"""
  <h2><span class="dot"></span>全部觀察紀錄（{len(rows)} 個交易日）</h2>
  <div class="scroll">
  <table class="tcards">
    <tr><th>資料日</th><th>加權指數</th><th>五項全滿足</th><th></th></tr>
{table}
  </table>
  </div>
  <div class="note">
    統計範圍為當日成交金額<strong>上市前 35 名 ＋ 上櫃前 15 名</strong>（4 位數代號個股，不含 ETF／權證）；
    資料來源為證交所與櫃買中心的每日收盤行情、三大法人（上櫃另有融資融券）公開資料，以及 Yahoo 股市日線。<br>
    <strong>內容為公開資料的整理與觀察，不構成任何投資建議</strong>；不報牌、不預測、不下買賣決策。
  </div>
""" + FOOT.format(cat="股市觀察")
    open(os.path.join(SITE, "stock", "index.html"), "w", encoding="utf-8").write(body)
    return len(rows)


def build_toeic():
    dirs = [os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(SITE, "toeic", "*", "index.html"))]
    # 每月題組（YYYY-MM）獨立列在最前面，不能被 Part 白名單過濾掉（否則成了孤島頁）
    months = sorted([d for d in dirs if re.fullmatch(r"\d{4}-\d{2}", d)], reverse=True)
    # 分題型練習的 15 個題組頁與總表頁由 practice/ 索引頁統一入口，不列進分類頁表格（否則表格會多 16 列）
    dirs = [d for d in dirs if not re.match(r"p7-s\d+$", d) and d != "practice"
            and not re.fullmatch(r"\d{4}-\d{2}", d)]
    order = {"p7-full": 0, "p6-full": 1, "p5-full": 2, "p1-full": 3, "p4-full": 4,
             "p3-full": 5, "p2-sample": 6}
    dirs = sorted([d for d in dirs if d in order], key=lambda d: order[d])
    month_cards = []
    for d in months[:3]:
        h = open(os.path.join(SITE, "toeic", d, "index.html"), encoding="utf-8").read()
        t = txt(re.search(r"<title>(.*?)</title>", h, re.S).group(1)).split("｜")[0]
        meta = re.search(r'<p class="meta">([^<]+)</p>', h)
        sub_txt = txt(meta.group(1)) if meta else ""
        month_cards.append(f"""  <div class="card">
    <span class="tag">每月題組</span>
    <h3>{t}</h3>
    <p>{sub_txt}</p>
    <a class="btn" href="{d}/">看這個月的題組 →</a>
  </div>""")
    rows, cards = [], []
    for i, d in enumerate(dirs):
        h = open(os.path.join(SITE, "toeic", d, "index.html"), encoding="utf-8").read()
        t = txt(re.search(r"<title>(.*?)</title>", h, re.S).group(1)).split("｜")[0]
        sub = re.search(r'<div class="sub">([^<]+)</div>', h)
        sub_txt = txt(sub.group(1)) if sub else ""
        nq = len(re.findall(r'data-q="[0-9]+"', h))   # 別依賴屬性順序（p6-full 是 data-q 在前）
        has_audio = "audio/" in h
        btn = "題目與詳解（可作答計分）→" if not has_audio else "題目、詳解與音檔 →"
        rows.append((t, sub_txt, nq, d))
        if i < 2:
            cards.append(f"""  <div class="card">
    <span class="tag">{'最新' if i == 0 else '已上線'}</span>
    <h3>{t}</h3>
    <p>{sub_txt}（{nq} 題・可線上作答計分）</p>
    <a class="btn" href="{d}/">{btn}</a>
  </div>""")
    table = "\n".join(
        f'    <tr><td class="d">{r[0]}</td><td>{r[1]}</td><td data-label="題數">{r[2]} 題</td>'
        f'<td><a href="{r[3]}/">進入 →</a></td></tr>' for r in rows)
    body = HEAD.format(title="多益英文｜小R頻道",
                       desc="小R頻道的多益英文練習：題目自行撰寫、聲音為語音合成，未使用 ETS 的試題或音檔；附中文詳解與音檔。")
    body += """  <header>
    <h1>多益英文</h1>
    <div class="sub">題目自行撰寫・語音合成・節奏依實際考場</div>
    <hr class="rule">
      <p class="lead">
      七個 Part 都做成可以真的作答、當場計分的完整題組；節奏照實際考場
      （四種口音、題目到選項 2 秒、作答 5 秒），另外附一個「用唸的」詳解音檔，通車時可以聽。<br>
      <b>第一次來</b>先看〈考前必讀〉（題型分配、時間、考場規則一頁看完）；
      已經知道要練哪個 Part，就直接從下面的題組進去。
    </p>
</header>
  <h2><span class="dot"></span>考前必讀</h2>
  <div class="card">
    <span class="tag">攻略</span>
    <h3>TOEIC 聽力與閱讀：題型分配、答題技巧、注意事項</h3>
    <p>七個部分的題數、時間分配、常見陷阱與考場規則一次整理（四種口音與分數制度也一起說明）。</p>
    <a class="btn" href="guide/">看完整攻略 →</a>
  </div>
  <div class="card">
    <span class="tag">分題型練習</span>
    <h3>Part 7 題組練習總表：15 個題組、按題型找弱點</h3>
    <p>54 題拆成 15 個題組，每一組都能線上作答、送出計分，並顯示你在各題型的正確率，詳解預設隱藏。推論題有 9 組、目的題 5 組、NOT/EXCEPT 4 組 —— 就從你弱的那一型開始練。</p>
    <a class="btn" href="practice/">按題型找弱點 →</a>
  </div>
""" + "\n".join(month_cards) + "\n".join(cards) + f"""
  <h2><span class="dot"></span>每月題組（{len(months)}）</h2>
  <div class="scroll">
  <table class="tcards">
    <tr><th>月份</th><th>內容</th><th></th></tr>
""" + "\n".join(
        f'    <tr><td class="d">{d}</td><td>{txt(re.search(r"<title>(.*?)</title>", open(os.path.join(SITE, "toeic", d, "index.html"), encoding="utf-8").read(), re.S).group(1)).split("｜")[0]}</td><td><a href="{d}/">進入 →</a></td></tr>'
        for d in months) + f"""
  </table>
  </div>
  <h2><span class="dot"></span>全部題組（{len(rows)}）</h2>
  <div class="scroll">
  <table class="tcards">
    <tr><th>題組</th><th>內容</th><th>題數</th><th></th></tr>
{table}
  </table>
  </div>
  <div class="note">
    題目與語音<strong>全部自行製作</strong>：題目自行撰寫、聲音由語音合成產生，<strong>不使用 ETS 的試題或音檔</strong>；
    「TOEIC／多益」是 ETS 的註冊商標，此處僅為描述性使用（指相同題型結構），不代表 ETS 授權、合作或認可。
  </div>
""" + FOOT.format(cat="多益英文")
    open(os.path.join(SITE, "toeic", "index.html"), "w", encoding="utf-8").write(body)
    return len(rows)


if __name__ == "__main__":
    print("股市觀察：", build_stock(), "個交易日")
    print("多益英文：", build_toeic(), "個題組")
    try:
        import build_homepage
        build_homepage.build()          # 首頁＝跨分類最新動態＋分類入口
    except Exception as e:
        print("⚠ 首頁產生失敗：", type(e).__name__, e)

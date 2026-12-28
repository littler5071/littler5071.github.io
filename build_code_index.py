# -*- coding: utf-8 -*-
"""產生「程式設計」分類頁 code/index.html（可重複執行）。

ARTICLES 是這個分類的文章清單；`build_homepage.py` 會匯入它，把最新幾則放上首頁。

用法：python build_code_index.py [網站根目錄]
"""
import os
import sys

SITE = sys.argv[1] if len(sys.argv) > 1 else "/home/littler5071/opencode/圖片生成/小R頻道_網站"

ARTICLES = [
    dict(title="沒登入、沒 OTP，錢卻被轉走：永豐銀 4,176 萬盜轉事件",
         date="2026/11/07", length="事件分析", btn="看完整拆解 →",
         url="sinopac-2026-11/",
         desc="418 人、427 筆、4,176 萬元。受害客戶沒有登入、沒有收到簡訊驗證碼，錢就被轉走。"
              "整理時間軸（09:29 第一通電話到 13:47 止住）、三個設計缺陷（可列舉帳號、每筆剛好 10 萬、"
              "P 開頭集中）、原因分層，以及為什麼專家懷疑這更像測試失控。"),
    dict(title="我故意寫了 20 個弱點，讓 11 個免費資安工具來抓：誰抓到、誰漏掉、涵蓋率多少",
         date="2026/10/30", length="Shorts 1:06＋長片 3:13＋完整對照表",
         url="vulnlab-coverage-2026-10/", video="https://youtu.be/M3CFFc2aHUU",
         desc="CWE 對照實驗：Rust／C#／Python 各植入 SQL 注入、指令注入、路徑穿越、硬編碼憑證、MD5、"
              "TLS 驗證關閉，加一個已知漏洞相依，共 20 個弱點。用 syft、grype、trivy、OSV、sbomqs、Semgrep、"
              "Bandit、gitleaks、.NET 分析器、Clippy 全跑一輪，並編出 Windows／Linux／ARM64（含 Apple M 系列 Mach-O）。"
              "結果：Python 100%、C# 71%、Rust 17%；另有一段「掃描範圍實驗」：C# 只掃原始碼 0 個元件、全目錄 400 個。"),
    dict(title="有哪些公司在用 Rust？公司清單＋熱門專案排行",
         date="2026/10/13", length="清單",
         url="rust/projects/",
         desc="Linux 核心、Windows、Android、Chrome、AWS、Cloudflare、Discord、Meta、1Password、Shopify、Figma "
              "採用 Rust 的官方數字與來源，加上 15 個熱門 Rust 開源專案的 GitHub 星星數排行（附覆核指令）。"),
    dict(title="Rust 最擅長什麼？9 個場景與該用／不該用對照",
         date="2026/10/13", length="整理",
         url="rust/best-for/",
         desc="九個最適合 Rust 的場景：系統核心、TLS/DNS、高併發網路服務、命令列工具、WebAssembly、儲存引擎、"
              "遊戲引擎、資料處理、AI 基礎設施。每個都附官方來源，也附「什麼情況不適合」。"),
    dict(title="Rust：最受推崇的語言，卻只有 14.8% 的人在用——我把數據攤開看",
         date="2026/10/12", length="分析",
         url="rust/",
         desc="Rust 連續多年拿下 Stack Overflow 最受推崇語言（2025 年 72%），實際使用卻只有 14.8%，"
              "落差本身就是重點。這篇只擺官方數據：微軟與 Google 都指出約 70% 的嚴重漏洞是記憶體安全問題；"
              "Google Android 團隊實測 Rust 的記憶體安全缺陷密度是每百萬行 0.2 個、C/C++ 約 1000 個，"
              "差距約 1000 倍，記憶體安全漏洞占比首度降到 20% 以下，回滾率只有 C++ 的四分之一、"
              "審查時間少 25%。缺點也照實寫：複雜度被 45.2% 的人列為障礙、導入前 3～6 個月速度下降 30～50%，"
              "以及 Rust 自己出過的漏洞（CVE-2025-48530）。最後附一張什麼情況該用／不該用的對照表。"),
    dict(title="把重複的電腦操作，變成自己會跑的流程",
         date="2026/10/01", length="功能總覽",
         url="rpa-overview/",
         desc="一套 Windows 自動化工具的功能總覽：錄一次、補上判斷與迴圈，再讓它排程自己跑。"
              "「步驟」選單分成四類、共 31 個可以自己加的動作；內建 14 支示範腳本"
              "（其中 9 支不需要操作視窗，可以直接用命令列執行）。"
              "也一併寫清楚它不適合哪些情況：需要桌面的腳本不能無人值守、"
              "找圖對畫面變化敏感、防毒軟體可能誤判。"),
    dict(title="讓電腦自己開程式、打字，還會「看畫面」找按鈕點下去",
         date="2026/10/05", length="系列 2／5：基本操作",
         url="rpa-basic/",
         desc="一支示範腳本從頭到尾沒有人碰鍵盤：自己啟動記事本、輸入中文、全選複製、存成變數，"
              "最後示範找圖點擊——拿畫面截下來的一小塊去比對整個畫面，找到就點下去，文字當場變粗，"
              "全程沒有輸入任何滑鼠座標。也寫了容差與搜尋區域怎麼調、什麼時候該用找圖。"),
    dict(title="會重複做事的流程，才叫做自動化｜RPAHelper 變數與迴圈實測",
         date="2026/10/01", length="系列 3／5：變數與流程",
         url="rpa-flow/",
         desc="變數與流程類 11 個動作。變數可以跨腳本共用（子巨集用同一份，呼叫端可覆寫），"
              "修飾詞與預設值讓同一支腳本換個參數就是另一件事；條件判斷除了大小與包含，"
              "還能檢查檔案存在、視窗存在、程序執行中。"),
    dict(title="讓電腦自己執行別的程式、讀寫檔案、擷取畫面｜RPAHelper 實測",
         date="2026/10/01", length="系列 4／5：系統與檔案",
         url="rpa-system/",
         desc="系統與檔案類 8 個動作。執行外部程式可以等待、取得輸出，並把結束代碼存進變數來判斷成敗；"
              "檔案讀寫支援 UTF-8／Big5 與附加模式；螢幕擷取可指定視窗或區域存成 PNG，"
              "加上時間戳記就不會覆蓋前一次。"),
    dict(title="出錯會自己處理、成功會回報｜RPAHelper 等待與訊息實測",
         date="2026/10/01", length="系列 5／5：等待與訊息",
         url="rpa-wait/",
         desc="等待與訊息類 4 個動作。核心觀念：能用「等待視窗／等待圖片／等待程序」就不要用固定等待；"
              "顯示訊息是唯一真的需要人在旁邊的動作；停止播放可以指定成功或失敗，"
              "決定排程看到的結束代碼。"),
    dict(title="不用寫程式，讓電腦自己批次輸入多筆資料",
         date="2026/09/28", length="示範＋解析",
         url="rpa-demo/",
         desc="兩支腳本的實際錄影：一支先在 Excel 裡把整批資料準備好"
              "（用「等待視窗」取代固定延遲：開得慢會等、開得快不會多等）；"
              "另一支把這些資料批次送進另一個程式，換行時自動回到下一列開頭。"
              "同一套迴圈換掉目標程式，就能套用到其他應用程式或網頁表單。附兩支腳本的完整步驟表。"),
    dict(title="GitHub 星星數最高的 20 個專案：我在它們身上看到的三件事",
         date="2026/09/26", length="分析", url="github-top20/",
         desc="依星星數抓下前 20 名並實際分類：12 個是「清單／學習資源」、"
              "5 個是 2025 年之後才出現的 AI 助理專案、只有 2 個是真正會被執行的軟體。"
              "結論是星星數量的不是使用量，而是「有多少人想收藏」——"
              "所以不要用星星數挑工具。"),
]

HEAD = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>程式設計｜小R頻道</title>
<meta name="description" content="小R頻道的程式設計：把實際寫過、量過、踩過坑的東西記錄下來，附可複驗的數字與做法。">
<link rel="stylesheet" href="../css/index.css">
<style>
  h2{font-size:clamp(19px,3.2vw,25px);margin:38px 0 10px;display:flex;align-items:center;gap:10px}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>程式設計</h1>
    <div class="sub">實際寫過、量過、踩過坑的東西・附可複驗的數字</div>
    <hr class="rule">
      <p class="lead">
      這裡是我真的動手寫過、量過、踩過坑的程式題目：RPA 自動化、Rust 數據分析、
      資安工具實測、GitHub 熱門專案觀察，每篇都附可以自己複驗的數字與做法。<br>
      <b>第一次來</b>——想追最近的事件拆解，讀〈沒登入、沒 OTP，錢卻被轉走：永豐銀 4,176 萬盜轉事件〉；
      想看自動化全貌，讀〈把重複的電腦操作，變成自己會跑的流程〉；想看工具實測，讀〈我故意寫了 20 個弱點，讓 11 個免費資安工具來抓〉。
    </p>
</header>
"""

FOOT = """
  <footer>
    小R頻道 · 程式設計 ｜ <a href="https://www.youtube.com/channel/UCl-5q4SoIybOvibMN1kRpsw">youtube.com/@小R-c4q</a>
  </footer>
</div>
</body>
</html>
"""


def build():
    cards, rows = [], []
    for i, a in enumerate(ARTICLES):
        tag = "最新" if i == 0 else "已上線"
        cards.append(f"""  <div class="card">
    <span class="tag">{tag}</span><span class="tag" style="color:var(--soft)">{a['length']}</span>
    <h3>{a['title']}</h3>
    <p>{a['desc']}</p>
    <a class="btn" href="{a['url']}">{a.get('btn', '看文章 →')}</a>
  </div>""")
        rows.append(f'    <tr><td class="t-lb" data-label="日期">{a["date"]}</td>'
                    f'<td class="t-tt">{a["title"]}</td>'
                    f'<td class="t-lb" data-label="類型">{a["length"]}</td>'
                    f'<td><a href="{a["url"]}">{a.get("btn", "看文章 →")}</a></td></tr>')
    body = HEAD + "\n".join(cards) + f"""
  <h2><span class="dot"></span>全部文章（{len(ARTICLES)}）</h2>
  <div class="scroll">
  <table class="tcards">
    <tr><th>日期</th><th>標題</th><th>類型</th><th></th></tr>
{chr(10).join(rows)}
  </table>
  </div>
  <div class="note">
    這個分類放的是我自己寫過、實際跑過的東西：數字都指得出出處，做法都寫成可以照著做的步驟；
    不確定或沒證明的地方會直接標明。
  </div>
""" + FOOT
    os.makedirs(os.path.join(SITE, "code"), exist_ok=True)
    p = os.path.join(SITE, "code", "index.html")
    open(p, "w", encoding="utf-8").write(body)
    print("wrote", p, len(body), "chars；文章", len(ARTICLES), "則")
    return len(ARTICLES)


if __name__ == "__main__":
    build()

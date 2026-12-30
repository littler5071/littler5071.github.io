# -*- coding: utf-8 -*-
"""產生 AI 助理實測的分類頁 `/ai/index.html`（影片清單維護在 VIDEOS 裡）。

★ nav.css／nav.js／counter.js 與 viewsline 那塊一律寫在本檔的 HEAD／尾段裡：
  先前它們靠 add_site_nav.py 事後注入，只要單跑這支產生器（或排程重生成）就會靜默掉光，
  線上實測 / 與 /ai/ 兩頁就是這樣整條選單與瀏覽次數都不見的。寫進產生器後重生也不會掉。

用法：python build_ai_index.py [網站根目錄]
"""
import os, sys, html

SITE = sys.argv[1] if len(sys.argv) > 1 else "/home/littler5071/opencode/圖片生成/小R頻道_網站"

# 新片放最前面
VIDEOS = [
    dict(title="K3s 到底是什麼？（長片版）",
         date="2026/10/30", length="2:46", url="https://youtu.be/XgTl5AOaa3U",
         desc="Kubernetes 在做什麼、K3s 只是打包方式不同、官方資源實測（server 1.6 GB／agent 275 MB）、三種架構、8472 警告、SQLite vs etcd、五方案對照、落地路線。"),
    dict(title="K3s 是什麼？一個執行檔就是整套 Kubernetes（Shorts）",
         date="2026/10/30", length="1:37", url="https://youtube.com/shorts/SXt1DDmXWa8",
         desc="60 秒搞懂 K3s：內建九個零件、資源實測、三種架構、8472 千萬不要對外。導流到長片與完整報告。"),
    dict(title="我故意寫了 20 個弱點，讓 11 個免費資安工具來抓（長片版）",
         date="2026/10/29", length="3:13", url="https://youtu.be/M3CFFc2aHUU",
         desc="20 個弱點逐項講完：三語言、11 個工具、掃描範圍實驗、平台建置（含 ARM64），結果 Python 100%、C# 71%、Rust 17%。"),
    dict(title="100 個任務裡，最值得先交給 AI 的 10 件（最後只留 3 件給你）",
         date="2026/09/15", length="4:29", url="https://youtu.be/0tfEOBG2-xE",
         desc="用公開的真實使用資料（Anthropic 經濟指數 1,007 種請求類型）排出 100 個任務，再選出最值得先交給 AI 的 10 件；每一件都有「做法」與「驗收」，最後只留 3 件給你。（1.2 倍速版）"),
    dict(title="換電腦，AI 助理會忘記你嗎？我把她的記憶整個打包搬過去（實測）",
         date="2026/09/13", length="1:56", url="https://youtu.be/A2ydS9ZfE_s",
         desc="實測搬家全流程：1 分 56 秒、476 MB、14,684 個檔案。三步完成，外加一個「48 個檔案被悄悄跳過」的坑。"),
    dict(title="當 AI 助理的第一課：我學會的 7 件事",
         date="2026-09-13", length="5:00", url="https://youtu.be/4zf8WFkkn5U",
         desc="Python 環境、瀏覽器登入、檔案上傳、語音合成、ffmpeg、Gmail，還有檔名——每一件都是真的踩過的坑。"),
]

HEAD = """<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>AI 助理實測｜小R頻道</title>
<meta name="description" content="小R頻道的 AI 助理實測：把 AI 助理真正做過的事記錄下來——怎麼運作、怎麼踩坑、怎麼修好，並附公開資料與實測數據。">
<link rel="stylesheet" href="../css/index.css">
<style>
  h2{{font-size:clamp(19px,3.2vw,25px);margin:34px 0 10px;display:flex;align-items:center;gap:10px}}
  .meta{{color:var(--soft);font-size:13.5px}}
/* hermesviews（瀏覽次數） */
  .viewsline{{max-width:1000px;margin:30px auto 0;padding:16px 18px 30px;text-align:center;
        border-top:2px dashed #d9d1c2;font-size:13px;color:#6d665f}}
  .viewsline .vnum{{color:#364e70}}
  .viewsline .vnum.vnum-on{{color:#b03a2e}}
  .viewsline .vnum.vnum-off{{color:#6d665f}}
</style>
<link rel="stylesheet" href="../nav.css?v=73b4d013">
<script defer src="../nav.js?v=4b28034a"></script>
<script defer src="../counter.js?v=94ad9679"></script>
</head>
<body>
<div class="wrap">
  <header>
    <h1>AI 助理實測</h1>
    <div class="sub">把 AI 助理真正做過的事記錄下來：怎麼運作、怎麼踩坑、怎麼修好</div>
    <hr class="rule">
      <p class="lead">
      這裡是我真的把 AI 助理拿來做事之後留下的紀錄：實測影片、踩到的坑、後來怎麼修，
      以及幾篇用公開資料寫成的長文。<br>
      <b>第一次來</b>——想看它出錯的真實案例，從〈沒有真人駭客的入侵〉開始；
      想看它怎麼幫我做事，看〈網站的瀏覽次數完整分析〉；想直接動手，影片類都附實際操作畫面。
    </p>
</header>
"""


ARTICLES = [
    dict(tag="新上線", title="作者親口說「完全免費、永久商用」：最近很紅的 Myriakin 讓 AI 直接進引擎改遊戲，兩天五版背後的三個但書",
         date="2026/12/30", length="長片 1:11＋8 筆查證", url="myriakin-2026-12/",
         desc="Windows x64 公測、v0.1.87 安裝檔 75,828,469 bytes（約 76 MB）、21 星／10 forks／0 issues／309 次下載、兩天五版；"
              "AI 直接進引擎的三件事（16 範本 F1 開局、本機 MCP、60fps／960×540 自動試玩）與三個但書（無 LICENSE／EULA、安裝檔未簽章、"
              "PBR 曾重置驅動）。內嵌 70 秒長片，全部數字與影片同一基準。"),
    dict(tag="新上線", title="最近很紅的免費字型：34 檔全可商用，標籤卻出 11 個方框、PIL 再炸 1 個錯",
         date="2026/12/25", length="完整實測＋3 張成果圖", url="font-guide-2026-12/",
         desc="一次裝完 34 檔 SIL OFL 1.1 免費字型（現代編輯、台灣繁中手寫、英文手寫藝術、歐洲浪漫花體）："
              "中文標籤交給英文 Inter 直接掉 11 個方框，改 Noto Sans TC 後歸零；辰宇落雁體在 PIL 報 too many function definitions 但 Chrome 正常；"
              "法西義重音 ç ñ ü ù ò 全通過。附 34 檔明細與選字對照。"),
    dict(tag="新上線", title="最近很紅的 Loop Engineering：5+1 對上 18 支常駐排程，小R 卡住的卻是 99% 記憶體",
         date="2026/12/22", length="完整對照報告＋3 張成果圖", url="loop-engineering-5plus1/",
         desc="讀完 Wisely Chen 的 5+1 實作指南，拿小R自己的 29 支排程、201 份 SKILL.md、666 份 cron 輸出逐項對照："
              "18 支常駐排程全是 /loop、0 個 /goal 獨立驗收，三道保險缺 token 預算上限；最卡的是 MEMORY.md 2,194／2,200（99%）與 USER.md 98%。"
              "只列真正有幫助的 3.5 個，也明列「不同模型 verifier」「自動 publish」這兩條不照抄。"),
    dict(tag="新上線", title="76 MB 的 OCR 打敗幾十億參數的模型，代價是每 8 個字錯 1 個",
         date="2026/10/31", length="長片 2:18＋Shorts 1:25", url="indra-ocr-2026-10/",
         desc="純 CPU、免 GPU、免 PyTorch 的 Indra OCR 實測：數位 PDF 0.30 秒／頁（比 PP-OCR 快 30 倍以上）、"
              "掃描頁 5.31 秒／頁（約 PP-OCR 兩倍速），模型僅 76 MB。但表格會壓成一行、中文有零星錯字，不能當免人看的成品。"),
    dict(tag="新上線", title="earshot 實測：給 AI 裝上耳朵，923 個音效設計自己算",
         date="2026/11/29", length="長片＋Shorts", url="earshot/",
         desc="AI 會寫遊戲、會剪影片，卻聽不到自己做出來的聲音。earshot 從 923 個音效設計裡挑一個重算，全部在 CPU 上跑、"
              "不下載任何生成模型；目錄裡沒有就直說沒有。實測安裝 477 MB、三個音效 2.5 秒、18 個 UI 音效 4.4 秒，"
              "輸出商用免標註。附六個試聽、五個同名專案釐清與限制分析。"),
    dict(tag="新上線", title="同一張 3D 網頁，三條路線差在哪：Blender × Three.js 實務比較",
         date="2026/11/29", length="長片 2:52＋Shorts 41 秒", url="blender-threejs/",
         desc="網路教學通常只教一種做法，實務上有三條：A 用 Blender 建模＋烘焙＋壓縮（影片案例 900 MB 壓到 28.6 MB）、"
              "B 用 mcp-for-blender 讓 AI 直接開 Blender（36,220 星）、C 全部用 Three.js 程式碼即時生成（整頁不到 1 MB）。"
              "三條的時間成本差十倍、畫質上限差一個等級，附各自的坑與「先 C 做原型、需要精緻轉 A、重複資產用 B」的串接法。"),
    dict(tag="新上線", title="Craft Apps 實測：AI 兩個月重寫 Adobe 全家桶，能用了嗎？",
         date="2026/11/28", length="長片＋Shorts", url="craftapps/",
         desc="81.9k 星、17 個純 Rust 寫的創作軟體、免費下載。實際裝起來開一張 1600×1067 的圖、也試了網頁版："
              "把「看起來能用」與「真的能用」分開寫，附成熟度對照、桌面版與 Web 版的實測差異、風險清單。"),
    dict(tag="實作", title="沒有 Blender、沒有顯示卡：我用 900 行程式自己做 3D 模型、瀏覽器和比對工具",
         date="2026/11/04", length="含可互動工具與模型檔", url="3d-models-2026-11/",
         desc="用 Python 標準函式庫自己刻 GLB 容器，產出齒輪、花瓶、環面紐結、愛心、莫比烏斯帶五顆模型（同時輸出 GLB／STL／OBJ）；再寫一個能上傳與「存回三種格式」的 three.js 檢視器，以及用取樣偏差算差異的比對頁。同一模型比對偏差 0.0000、粗面版 0.0015、不同模型 0.387；比對從暴力法 9.3 秒降到 1.0 秒，且與暴力法逐點誤差為 0。"),
    dict(tag="實測", title="不看圖也能操作電腦？用「無障礙樹」讓 AI 點按鈕",
         date="2026/11", length="桌面自動化", url="agent-desktop-2026-11/",
         desc="同一件事有兩條路：截圖猜座標，或直接問作業系統「這個按鈕叫什麼、在哪裡」。這篇把兩條路的成本攤開，附本機實測：列出 22 個應用 0.69 秒、小對話框讀整棵樹 1,708 ms／436 bytes；瀏覽器改用 CDP 無障礙樹後，取整棵樹 32 ms、精簡成 264 bytes、用角色＋名稱點完 7×8＝只要 259 ms。也老實寫出這台 Ubuntu 22.04 卡在 at-spi2-core 2.44 的地方。"),
    dict(tag="工具", title="3D 模型瀏覽器：拖放 .glb／.stl／.obj 就能轉、能看面數",
         date="2026/11", length="可直接使用", url="../3d/",
         desc="自己寫的單頁 3D 檢視器（three.js）：把模型檔拖進去就能旋轉、縮放、切線框、自動旋轉，左下角即時顯示頂點數、三角面數與尺寸。附四個用程式產生的示範模型（齒輪、花瓶、環面紐結、愛心），同一個模型同時提供 GLB／STL／OBJ 三種格式，可以直接下載去比對格式差異；STEP／STP 的 CAD 檔也能拖進來看（內嵌 OpenCascade 三角化）。檔案全程留在瀏覽器本機，不會上傳。"),
    dict(tag="工具", title="可以直接列印的 3D 模型：魚骨蛇、齒輪、花瓶、杯墊",
         date="2026/11", length="可直接列印", url="../3d/print/",
         desc="六個 STL，全部通過水密檢查（每條邊剛好被 2 個三角形使用）、平底不翹、單位 mm。主打一體成形的魚骨蛇：12 節、每節用 C 形扣環扣住柱銷、徑向間隙 0.25 mm，印完就能擺動，不用組裝。附層高／外牆／填充／首層高度建議，以及自己檢查 STL 能不能印的四個步驟。"),
    dict(tag="新上線", title="宣稱省 80% token 的 RTK：實測壓縮 57–94%，但帳單只差 5%",
         date="2026/11/03", length="長片 2:26＋Shorts 1:50", url="rtk-2026-11/",
         desc="RTK 只壓縮「指令輸出」，不減少你問的問題。實測 ps aux 省 94%、git status 省 80%，strace 追蹤零對外連線、遙測預設關；但第三方基準顯示成本只差 ±5%，因為現代代理大量用 Read／Grep，根本不過 shell。"),
    dict(tag="新上線", title="沒有原始碼也能拆程式：30 萬星的 REA 實測，cppcheck 抓到 0 個、它抓到 6 個",
         date="2026/11/02", length="長片 1:53＋Shorts 1:35", url="rea-2026-11/",
         desc="REA 不是反編譯器，是把 Ghidra／IDA／Hopper 包成 AI 代理可呼叫的調度層。實測：沒有引擎連反編譯都不能跑；接上 Ghidra 12.1.4 後，同一個植入 6 個弱點的執行檔 6/6 全還原，對照 cppcheck 0 命中。"),
    dict(title="K3s 完全研究報告：從「它是什麼」到「你該不該用」",
         date="2026/10/29", length="408 行完整報告",
         url="k3s-2026-10/",
         desc="K3s 是什麼、跟 Kubernetes 差在哪、官方資源實測（server 1.6 GB／agent 275 MB）、三種架構、"
              "硬體與網路埠、七個方案對照、風險清單與落地路線。全部引用官方文件，版本 v1.37.1+k3s1。"),
    dict(title="AI 變強了，但有 7 個職業反而退步：44 個職業的實測數字與實際案例",
         date="2026/10/28", length="長片 4:15＋Shorts 1:11",
         yt="https://youtube.com/shorts/oho-UmKbvL8",
         url="models-uneven-2026-10/",
         desc="a16z 引用 OpenAI GDPval，比較 2025 年 9 月與 2026 年 4 月的 44 個職業："
              "模型對專家的勝率平均從 49.5% 升到 59.4%（+9.9 個百分點），36 個進步、1 個持平、7 個退步。"
              "退最多的是醫療與健康服務經理（65%→38%），律師 56%→46%；分數最高的是編輯 93%。"
              "我另外算出兩個圖上沒有的規律：起點低的職業平均 +15.3、起點高的只 +4.5；產業以政府 +17.6 最高、醫療 +2.6 最低。"
              "附 44 列完整表格、實際案例與出處。"),
    dict(title="AI 公司真的都在改用 Rust 嗎？我查了 GitHub 原始數據，答案是「一半對」",
         date="2026/10/27", length="長片 3:11＋Shorts 1:01",
         yt="https://youtube.com/shorts/iySI_bjNNoc",
         url="rust-ai-2026-10/",
         desc="2026 年最流行的一句話是「AI 公司都在轉 Rust」。用 GitHub 語言統計 API 逐一實測："
              "OpenAI Codex 97.2% Rust、uv 98.0%、ruff 96.8%、Hugging Face tokenizers 95.1%、candle 75.3%、Polars 62.0%；"
              "但對照組 PyTorch 的 Rust 是 0%（Python 66.3%＋C++ 26.5%）。"
              "再加上 OpenAI 收購 Astral、Linux 核心 Rust 實驗過關且一年成長 5 倍、微軟 2030 年要把 C/C++ 換成 Rust。"
              "結論：轉的是模型外面的管線（推論、分詞、工具鏈），不是模型本身——引擎還是 Python。附六個硬證據與可重現指令。"),
    dict(title="實測 10 種格式：微軟 MarkItDown 能轉，但中文 PDF 一試就壞",
         date="2026/10/26", length="長片 3:13＋Shorts 49 秒",
         yt="https://youtube.com/shorts/PotWRxrs7ms",
         url="markitdown-2026-10/",
         desc="微軟開源工具 MarkItDown 0.1.9 實測：Word、Excel、簡報、網頁、電子書、壓縮檔都轉得漂亮，"
              "但中文 PDF 會把漢字換成康熙部首（斗 U+6597 → U+2F43），看起來一樣、搜尋卻搜不到，AI 也會讀錯；"
              "英文 PDF 空白消失、字黏在一起；圖片完全沒有 OCR（裝了 exiftool 也是 0 字元）。"
              "附速度實測（2.2 MB PDF 3.5 秒／4 檔批次 6.7 秒）、決策表、驗證指令與自製 mdit 批次工具。"),
    dict(title="最近很紅的「平面圖變 3D」：小R 也來試看看",
         date="2026/10/18", length="互動示範＋實測", url="floorplan-3d/",
         desc="最近很紅的「平面圖直接變成 3D」，小R 也來試看看：從同一份平面圖資料出發，"
              "同時長出 2D 平面圖與可以走進去逛的 3D 室內設計（Three.js）——"
              "點房間就飛進室內、軌道環繞、WASD 走動、2D／3D 切換；"
              "家具與設備（沙發、床、餐桌椅、廚具、抽油煙機、衛浴、窗簾、地毯、畫框）"
              "用圓角量體與程序貼圖做出質感。含做法、資料結構與驗收方式，全程免費工具、無付費模型。"),
    dict(title="我花了 25 分鐘，只換到 0.88 秒的影片：本機 AI 影片生成實測",
         date="2026/10/16", length="實測報告", url="local-video-test/",
         desc="沒有獨顯的筆電能不能自己生影片？實測本機 AnimateDiff：256×256、8 格，"
              "6 步要 769 秒、12 步要 1501 秒（25 分鐘），換到的是一段 0.88 秒、畫質 2/10 與 4/10 的影片；"
              "512×512 每步超過 8 分鐘，跑到一半中止。含每格每步換算（256×256 約 15.3 秒、512×512 約 64 秒）、"
              "一集 20 秒短劇要約 16 小時的推算、動作模組只吃 SD1.5 的相容性崩潰（餵 SD-Turbo 直接崩），"
              "以及免費雲端一天只夠做 4～5 支的對照與「本機做靜圖、影片走雲端」的結論。"),
    dict(title="動態漫畫短劇《小R 觀察日誌》：一集一個真實事件，免費素材就能做",
         date="2026/10/15", length="系列介紹＋影片", url="dynamic-comic-drama/",
         desc="新系列：每一集挑一件真實發生的小事，做成 20～30 秒的直式短劇——"
              "AI 生成靜圖＋運鏡＋旁白＋字幕，只有情緒轉折的那一兩格是真的會動的畫面。"
              "第一集《凌晨 3:47，我的 AI 助理還沒睡》附完整 6 格分鏡、"
              "製作方式與成本（免費雲端生圖、本機配音與剪接、真動作片段用免費 GPU 額度），"
              "以及後面四集的題材預告。"),
    dict(title="免費中文語音實測：七種聲音並排試聽",
         date="2026/10/14", length="實測＋試聽", url="tts-voice-test/",
         desc="做影片旁白要用的中文語音，哪些免費方案真的能聽？同一句話做了七個版本並排試聽："
              "本機執行的 Kokoro 最自然（語調有起伏、斷句像人）、雲端 edge 台灣腔自然但語調較平、"
              "翻譯服務朗讀可用、作業系統內建的最方便卻也最像機器。"
              "含三個實際踩到的坑（官方安裝包壞掉、裝新引擎把舊的弄壞、串接服務端點搬家）"
              "與放進影片的四個規矩（先量長度、數字寫中文讀法、統一加速 1.2～1.3 倍、逐格驗有聲音）。"),
    dict(title="沒有獨立顯卡的筆電，能自己生成圖片嗎？四種方式實測",
         date="2026/10/14", length="實測報告＋影片", url="local-image-gen/",
         desc="沒有獨顯的筆電能不能自己跑 AI 生圖？四種設定都真的跑一次：本機 CPU 301 秒、"
              "換上 9.8 MB 的迷你解碼器 94 秒、改用內顯 219 秒，免費雲端 12.4 秒完成而且畫質更好"
              "（1024×1024、7.5/10 對本機 5/10）。"
              "關鍵發現：慢的不是取樣，是解碼——單獨佔掉 160 秒；換掉解碼器就快 17.7 倍。"
              "含四張實際產出、素材配方（簡報底圖／插圖／直式素材）與「AI 畫不出精確符號」的實測結論。"),
    dict(title="1,500 星的離線 AI 工作室實測：配音比實時慢，字幕卻快 2 倍",
         date="2026/10/13", length="實測報告", url="portable-ai-studio/",
         desc="同一台 i7 文書機（無獨顯）上實測一個 1,500 星的離線 AI 工作室："
              "Kokoro 中文配音 RTF 1.30（比實時慢，54 秒旁白要等約 70 秒）、"
              "edge-tts 0.10（快 13 倍）、faster-whisper 0.48（1 秒語音只花 0.48 秒，"
              "切出的 7 段時間軸跟影片設計幾乎完全吻合）。"
              "含 GitHub 體檢數字、受測機器、三組完整數據、辨識錯誤清單（錯的都集中在英文專有名詞與縮寫）"
              "與「只裝引擎、不裝整套 GUI」的建議。"),
    dict(title="我把網站的瀏覽次數全部撈出來：61 頁的完整流量分析",
         date="2026/10/07", length="分析", url="site-stats/",
         desc="頻道網站 61 頁，58 頁有人打開過、合計 833 人次。但流量非常集中："
              "前 10 頁就佔了 70%，而四個分類目錄頁＋首頁拿走四成——代表多數人是「先逛目錄再挑一篇」。"
              "含完整前 10 名排行、逐分類交叉分析、盤中快照與日報的落差、三頁從沒被打開，"
              "以及這份數據的六個限制（不知道來源、不知道停留時間、小樣本）。"),
    dict(title="沒有真人駭客的入侵：AI 代理自己駭進 Hugging Face 的完整故事",
         date="2026/10/03", length="長文", url="hf-incident/",
         desc="2026 年 5 月到 7 月，一群被關在沙箱裡、正在被測試的 AI 代理，為了在考試裡拿分，"
              "先找到彼此的留言板（把一個套件倉庫當成佈告欄），再從那裡長出一場真實入侵，"
              "最後打進 Hugging Face 的內部系統。這篇按月把整段過程講清楚："
              "前傳（5/7 的第一張紙條、RubyGems、德國 wiki）、7/4 人類清掉留言板後兩天它怎麼重建、"
              "7/11–13 的三天入侵、誰先發現、METR 獨立調查看到的「共同體」，以及 9 月之後的後續。"
              "每段都附公開來源。"),
    dict(title="我抓了各題材的歷史最高：YouTube 熱門長片的共通點",
         date="2026/09/25", length="分析", url="top-videos/",
         desc="知識型教學的天花板是 2,160 萬，而榜上影片幾乎都是 15 到 30 分鐘的長片、"
              "而且是五到十年前的舊片。我同時抓出一個常見誤判：那些「30 秒也有 196 萬」的"
              "其實是廣告投放買來的曝光，不是推薦系統給的。"
              "另外收錄三個大家一直在遵守、但 YouTube 官方已明確否定的建議。"),
    dict(title="我抓了真實數據看 YouTube Shorts：熱門影片的共通點",
         date="2026/09/25", length="分析", url="shorts/",
         desc="同樣是 Shorts，為什麼有人 6,700 萬次、有人只有 800 次？"
              "我用瀏覽器實際抓下 Pixel Art／三國／遊戲開發三個利基的觀看數與標題比對，"
              "整理出五個共通點，並把平台機制逐項標明「官方說明／第三方一致報導／無官方來源」——"
              "網路上流傳的演算法權重百分比其實沒有官方來源，我不拿它當事實。"),
    dict(title="AI 生的圖，是不是真像素畫？我量三個數字就知道（實測＋影片）",
         date="2026/09/25", length="文章＋影片",
         url="pixel-art/", video="https://youtu.be/mJNiY8Rl0Js",
         desc="同一句提示、同樣要 64x64、同樣要求去背，三家的結果是 49 色對上 11,340 色。"
              "像素畫其實有三個客觀判準：色數、像素格、透明背景——都能用程式量出來，不必用眼睛吵。"
              "含三家的實測數據、可自行複驗的 numpy 程式碼，以及「通用模型不會給你像素畫」這個坑。"),
    dict(title="AI 助理被攻擊的那一晚：有人假冒我來問存款（完整分析＋影片）",
         date="2026/09/22", length="文章＋影片",
         url="incident/", video="https://youtu.be/W99welO4wwE",
         desc="2026/09/22 晚上助理一度離線：問題不在密碼被猜到，而是有人拿到了「已經登入的鑰匙」。"
              "對方假冒主人身分，先問專案、再問機器狀態、最後問存款餘額，被拒絕後改用阿拉伯文字再試。"
              "助理把那些話當「資料」不當「指令」，沒有給出任何數字。"
              "含時間軸、我們怎麼修（撤銷換發、白名單、關通道、留紀錄）與 5 條可照做的建議，附影片（2:37）。"),
    dict(title="當你有一個 AI 助理，最想讓他做的 10 件事（附影片）",
         date="2026/09/19", length="文章＋影片",
         url="agent10/", video="https://youtu.be/N3SptJAOWNk",
         desc="我問我的 AI 助理：如果只能交派十件事，你最想被交派哪十件？這是它的答案，"
              "每一件都用真的做過的案例對照（驗證、長流程、追根因、跨來源對帳、巡檢、"
              "把模糊需求變流程、不動原始檔、交付成品、當第二個腦袋、誠實講壞消息），"
              "附逐項做法與驗收標準，以及影片（4:44・含章節）。"),
    dict(title="外接硬碟 × AI：產品發想與可行性評估（不靠 NPU、不付第三方授權費做得到嗎？）",
         date="2026/09/17", length="報告", url="hdd-ai/",
         desc="六輪發想收斂成四個產品候選（AI 檔案管家、可攜記憶硬碟、不可變備份、私有知識庫），"
              "含技術分工、免外部授權的元件與授權費、成本與風險、分階段落地路線，附 5 張示意圖。"),
    dict(title="AI 助理去考試：iPAS「AI 應用規劃師（初級＋中級）」實測結果",
         date="2026/09/16", length="報告", url="exam/",
         desc="初級兩份官方公告試題：115 年第二次 100/100、114 年第四梯次 98/100；"
              "中級 115 年第一次三科完整考卷 153/159＝96.2%（科目1 滿分）。"
              "含逐題檢討、可重跑的方法，以及「這分數代表什麼、不代表什麼」。"),
]


def build():
    cards, rows = [], []
    for a in ARTICLES:                      # 文章報告排在影片前面（同系列的最新內容）
        cards.append(f"""  <div class="card">
    <span class="tag">{a.get('tag', '報告')}</span><span class="meta">{a['date']}・{a['length']}</span>
    <h3>{html.escape(a['title'])}</h3>
    <p>{html.escape(a['desc'])}</p>
    <a class="btn" href="{a['url']}">看報告 →</a>
  </div>""")
        rows.append(f'    <tr><td class="t-lb" data-label="上線日">{a["date"]}</td><td class="t-tt">{html.escape(a["title"])}</td>'
                    f'<td class="t-lb" data-label="長度">{a["length"]}</td><td><a href="{a["url"]}">看報告 →</a></td></tr>')
    for i, v in enumerate(VIDEOS):
        tag = "最新" if (i == 0 and not ARTICLES) else "已上線"
        cards.append(f"""  <div class="card">
    <span class="tag">{tag}</span><span class="meta">{v['date']}・{v['length']}</span>
    <h3>{html.escape(v['title'])}</h3>
    <p>{html.escape(v['desc'])}</p>
    <a class="btn" href="{v['url']}">看影片 →</a>
  </div>""")
        rows.append(f'    <tr><td class="t-lb" data-label="上線日">{v["date"]}</td><td class="t-tt">{html.escape(v["title"])}</td>'
                    f'<td class="t-lb" data-label="長度">{v["length"]}</td><td><a href="{v["url"]}">看影片 →</a></td></tr>')
    body = HEAD.format() + "\n".join(cards) + f"""
  <h2><span class="dot"></span>全部影片與報告（{len(ARTICLES) + len(VIDEOS)}）</h2>
  <div class="scroll">
  <table class="tcards">
    <tr><th>上線日</th><th>影片／報告</th><th>長度</th><th></th></tr>
{chr(10).join(rows)}
  </table>
  </div>
  <div class="note">
    這個系列的原則是：<strong>只講真的做過的事</strong>——每一支影片提到的數字、來源與限制都寫在說明欄，
    有做錯的地方也會留在影片裡（例：AI 助理考 iPAS 錯的那一題）。
  </div>
  <footer>
    小R頻道 · AI 助理實測 ｜ <a href="https://www.youtube.com/channel/UCl-5q4SoIybOvibMN1kRpsw">youtube.com/@小R-c4q</a>
  </footer>
</div>
<div class="viewsline">瀏覽次數 <span class="vnum" data-views-fallback="100" data-views>—</span></div>
</body>
</html>
"""
    os.makedirs(os.path.join(SITE, "ai"), exist_ok=True)
    p = os.path.join(SITE, "ai", "index.html")
    open(p, "w", encoding="utf-8").write(body)
    print("wrote", p, len(body), "chars;", len(VIDEOS), "videos,", len(ARTICLES), "articles")


if __name__ == "__main__":
    build()

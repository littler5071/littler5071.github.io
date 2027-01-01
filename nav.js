/* 共用導覽列（hermesnav）— 模組化版
   ────────────────────────────────────────────────────────────
   以前選單是「產生時寫死進 62 個頁面」，所以改任何一個字都要重生全部頁面，
   而且「現在在哪一區」要在產生時逐頁判斷 —— 那個判斷寫錯就變成亮錯位置
   （/ai/ 子頁曾亮成「小R頻道」）。

   現在選單只在這一個檔案裡：
     · 要改項目／順序／名稱 → 改下面的 ITEMS，全站立刻跟著變，不用碰任何頁面
     · 亮框改成「看目前網址自動判斷」，不再有逐頁寫死的判斷 → 整類 bug 消失
     · 樣式在 nav.css

   頁面上的兩個標籤（由 add_site_nav.py 維護）：
     <link rel="stylesheet" href="{base}/nav.css?v=...">
     <script defer src="{base}/nav.js?v=..."></script>

   沒有 JS 時的退路：每一頁內容裡本來就有「← 回 XX」的連結，所以還是能走。
*/
(function () {
  'use strict';

  /* ── 要改選單就改這裡 ─────────────────────────────────────────
     brand: true 的那一項＝首頁；path 是「相對於網站根目錄」的路徑。 */
  var ITEMS = [
    { label: '小R頻道',   path: '',        brand: true },
    { label: 'AI 助理實測', path: 'ai/'     },
    /* children＝下拉群組：手機點一下展開，桌面滑過就開。
       外站用 href（絕對網址），站內用 path（相對網站根目錄）。 */
    { label: '股市', children: [
        { label: '每日觀察報告',   path: 'stock/' },
        { label: 'Rich趨勢觀察家', href: 'https://gogohome.mooo.com/', external: true, note: '即時查詢' }
      ] },
    { label: '教育進修', children: [
        { label: '多益英文', path: 'toeic/' },
        { label: '教育輔助', path: 'study/', note: '學習工具' },
        { label: '3D列印',  path: '3dprint/' },
        { label: '塔羅牌',   path: 'tarot/' }
      ] },
    { label: '新聞晨報',   path: 'news/'   },
    { label: '程式設計',   path: 'code/'   },
  ];

  var CLASS = 'hnav';          // 由 nav.css 決定長相

  /* ── 從自己的 script src 推出「到網站根目錄的相對前綴」 ────────
     同一份 nav.js 要能給 /ai/x/（../../）、/stock/20260930/（../../）
     和首頁（./）用，所以不能用寫死的路徑。 */
  function prefixOf() {
    var s = document.currentScript;
    if (!s) {
      var all = document.querySelectorAll('script[src]');
      for (var i = 0; i < all.length; i++) {
        if (/nav\.js(\?|$)/.test(all[i].getAttribute('src') || '')) { s = all[i]; break; }
      }
    }
    if (!s) return './';
    var src = s.getAttribute('src') || '';
    return src.replace(/nav\.js(\?.*)?$/, '') || './';
  }

  /* ── 目前這一頁「相對於網站根目錄」的路徑 ──────────────────────
     先把自己的前綴解析成絕對網址，再從目前路徑把它切掉。
     http 與 file:// 都能正確運作。 */
  function subPath(prefix, here) {
    var root;
    try { root = new URL(prefix, location.href).pathname; }
    catch (e) { root = '/'; }
    var p = here.replace(/index\.html$/, '');
    if (root && p.indexOf(root) === 0) p = p.slice(root.length);
    return p.replace(/^\/+/, '');
  }

  function build() {
    var prefix = prefixOf();
    var sub = subPath(prefix, location.pathname);
    var nav = document.createElement('nav');
    nav.className = CLASS;

    /* 下拉面板要放在 body 上（position:fixed），因為 nav 本身 overflow-x:auto
       會把 absolute 面板整個裁掉——這是實際踩過的坑。 */
    function makePanel(btn, kids) {
      var panel = document.createElement('div');
      panel.className = 'hdrop';
      kids.forEach(function (k) {
        var lk = document.createElement('a');
        lk.setAttribute('href', k.href || (prefix + k.path));
        if (k.external) { lk.setAttribute('target', '_blank'); lk.setAttribute('rel', 'noopener'); lk.className = 'ext'; }
        var t = document.createElement('span');
        t.textContent = k.label;
        lk.appendChild(t);
        if (k.note) {
          var nt = document.createElement('em');
          nt.textContent = k.note;
          lk.appendChild(nt);
        }
        panel.appendChild(lk);
      });
      document.body.appendChild(panel);

      function place() {
        var r = btn.getBoundingClientRect();
        panel.style.left = Math.max(8, Math.min(r.left, window.innerWidth - panel.offsetWidth - 8)) + 'px';
        panel.style.top = (r.bottom + 6) + 'px';
      }
      var leaveTimer = null;
      function open() {
        clearTimeout(leaveTimer);
        panel.classList.add('open');
        btn.classList.add('open');
        btn.setAttribute('aria-expanded', 'true');
        place();
      }
      function close() {
        clearTimeout(leaveTimer);
        panel.classList.remove('open');
        btn.classList.remove('open');
        btn.setAttribute('aria-expanded', 'false');
      }
      function links() { return panel.querySelectorAll('a'); }
      function focusFirst() { var l = links(); if (l.length) l[0].focus(); }
      /* 鍵盤可操作：焦點在觸發鈕時 Enter／空白／↓（或 Tab 且面板已開）進面板第一項；
         面板內 ↑／↓／Home／End 移動；Esc 收合並把焦點還給觸發鈕；
         Tab 從第一項 Shift+Tab 回觸發鈕、從最後一項 Tab 離開時收合。
         面板掛在 body 尾端，原本只用 Tab 不會進得去，所以要自己接。 */
      btn.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowDown' || e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          open();
          focusFirst();
        } else if (e.key === 'Tab' && !e.shiftKey && panel.classList.contains('open')) {
          e.preventDefault();
          focusFirst();
        }
      });
      panel.addEventListener('keydown', function (e) {
        var l = Array.prototype.slice.call(links());
        var i = l.indexOf(document.activeElement);
        if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
          e.preventDefault();
          if (l.length) l[(i + (e.key === 'ArrowDown' ? 1 : -1) + l.length) % l.length].focus();
        } else if (e.key === 'Home' && i >= 0) {
          e.preventDefault(); l[0].focus();
        } else if (e.key === 'End' && i >= 0) {
          e.preventDefault(); l[l.length - 1].focus();
        } else if (e.key === 'Escape') {
          e.preventDefault(); close(); btn.focus();
        } else if (e.key === 'Tab' && e.shiftKey && i <= 0) {
          e.preventDefault(); close(); btn.focus();
        } else if (e.key === 'Tab' && !e.shiftKey && i === l.length - 1) {
          close();
        }
      });
      panel.addEventListener('focusout', function (e) {
        if (!panel.contains(e.relatedTarget) && e.relatedTarget !== btn) close();
      });
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        // 桌面滑過就開，再點一次不關，避免游標要移去面板時消失；
        // 手機沒有 hover，點第二次才收合。
        if (panel.classList.contains('open') && window.innerWidth <= 760) close();
        else open();
      });
      btn.addEventListener('mouseenter', function () { if (window.innerWidth > 760) open(); });
      // 關鍵修正：按鈕與面板之間有 6px 間隙，直接 close() 會讓游標還沒進面板就消失。
      // 改成短延遲；游標一進面板就取消關閉。
      btn.addEventListener('mouseleave', function () {
        if (window.innerWidth <= 760) return;
        clearTimeout(leaveTimer);
        leaveTimer = setTimeout(close, 280);
      });
      panel.addEventListener('mouseenter', function () { clearTimeout(leaveTimer); });
      panel.addEventListener('mouseleave', function () { if (window.innerWidth > 760) close(); });
      document.addEventListener('click', function (e) {
        if (!panel.contains(e.target) && e.target !== btn) close();
      });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
      window.addEventListener('resize', function () { if (panel.classList.contains('open')) place(); });
      window.addEventListener('scroll', function () {
        if (panel.classList.contains('open') && !panel.matches(':hover')) close();
      }, { passive: true });
      return { panel: panel, close: close };
    }

    ITEMS.forEach(function (it) {
      if (it.children) {
        var g = document.createElement('a');
        g.className = 'lnk hgrp';
        g.setAttribute('href', '#');
        g.setAttribute('role', 'button');
        g.setAttribute('aria-haspopup', 'true');
        g.setAttribute('aria-expanded', 'false');
        g.textContent = it.label;
        var anyHit = it.children.some(function (k) {
          return k.path && sub.indexOf(k.path) === 0;
        });
        if (anyHit) g.className += ' on';
        nav.appendChild(g);
        var api = makePanel(g, it.children);
        g.addEventListener('click', function () {
          g.setAttribute('aria-expanded', api.panel.classList.contains('open') ? 'true' : 'false');
        });
        var cc = document.createElement('span');
        cc.className = 'caret';
        cc.textContent = '▾';
        g.appendChild(cc);
        return;
      }
      var a = document.createElement('a');
      a.className = it.brand ? 'brand' : 'lnk';
      a.setAttribute('href', it.href || (prefix + it.path));
      if (it.external) {
        a.className += ' ext';
        a.setAttribute('target', '_blank');
        a.setAttribute('rel', 'noopener');
      }
      a.textContent = it.label;
      // 亮框：首頁只有「完全在根目錄」才亮；其他分類用「開頭符合」。
      // （舊版就是在這裡把 ai 寫成「完全等於」，/ai/ 子頁才會亮錯。）
      var hit = it.external ? false : (it.brand ? (sub === '') : (it.path && sub.indexOf(it.path) === 0));
      if (hit) a.className += ' on';
      nav.appendChild(a);
    });

    var body = document.body;
    if (!body) return;
    var old = document.querySelector('nav.' + CLASS);
    if (old) old.remove();          // 保險：萬一頁面還留著舊的靜態選單

    /* WCAG 2.4.1 跳過重複導覽：第一個 Tab 顯示「跳至主要內容」，Enter 直接把
       焦點移到內文起點，Tab 不會再從選單第一項走起。平時收在畫面外、不影響版面。
       目標由 JS 標記，432 頁不必逐一改 HTML。 */
    var main = document.getElementById('main') ||
               document.querySelector('main,.wrap,article,header,h1');
    if (main) {
      if (!main.id) main.id = 'main';
      if (!main.hasAttribute('tabindex')) main.setAttribute('tabindex', '-1');
    }
    var skip = document.querySelector('a.hskip');
    if (main && !skip) {
      skip = document.createElement('a');
      skip.className = 'hskip';
      skip.href = '#main';
      skip.textContent = '跳至主要內容';
    }
    body.insertBefore(nav, body.firstChild);
    if (skip) body.insertBefore(skip, nav);

    /* 長頁「回到最上面」：只在頁高 > 3 倍視窗、且頁面沒有自己的 #toTop 時加入。
       捲過 300px 顯示，離頁底 120px 內隱藏，不壓住頁尾連結；44×44、native button 鍵盤可達。 */
    if (!document.getElementById('toTop') && !document.querySelector('button.htop')) {
      var htop = document.createElement('button');
      htop.type = 'button';
      htop.className = 'htop';
      htop.setAttribute('aria-label', '回到最上面');
      htop.textContent = '↑';
      body.appendChild(htop);
      function updTop() {
        var docH = document.documentElement.scrollHeight;
        var nearBottom = (docH - window.scrollY - window.innerHeight) < 120;
        htop.classList.toggle('show', docH > window.innerHeight * 3 &&
                                     window.scrollY > 300 && !nearBottom);
      }
      window.addEventListener('scroll', updTop, { passive: true });
      window.addEventListener('resize', updTop, { passive: true });
      htop.addEventListener('click', function () {
        window.scrollTo({ top: 0, behavior: 'smooth' });
      });
      updTop();
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', build);
  } else {
    build();
  }
})();

/* 小R頻道｜p7-s 系列題組鍵盤作答增強（WCAG 2.1.1／4.1.2）
   與各頁既有 inline 作答／計分邏輯共存：只補 radiogroup／radio 語意、
   roving tabindex 與方向鍵／Enter／空白鍵選答；實際作答仍交給原頁 click handler。 */
(function () {
  window.__quizKbdLoaded = 1;
  var qs = Array.prototype.slice.call(document.querySelectorAll('.q[data-q][data-a]'));
  if (!qs.length) return;

  function opts(q) { return Array.prototype.slice.call(q.querySelectorAll('.opts li')); }

  function sync() {
    qs.forEach(function (q) {
      var ul = q.querySelector('.opts');
      if (!ul) return;
      var lis = opts(q);
      if (!lis.length) return;
      var done = q.getAttribute('data-done') === '1';
      ul.setAttribute('role', 'radiogroup');
      ul.setAttribute('aria-label', '第 ' + q.getAttribute('data-q') + ' 題選項');
      var picked = -1;
      lis.forEach(function (li, i) {
        var on = li.classList.contains('sel');
        if (on) picked = i;
        li.setAttribute('role', 'radio');
        li.setAttribute('aria-checked', on ? 'true' : 'false');
        if (done) {
          li.setAttribute('aria-disabled', 'true');
          li.setAttribute('tabindex', '-1');
        } else {
          li.removeAttribute('aria-disabled');
          li.setAttribute('tabindex', (on || (picked < 0 && i === 0)) ? '0' : '-1');
        }
      });
    });
  }

  /* 原頁 inline 腳本會改 .sel／data-done：click 後同步更新 ARIA，MutationObserver 補其他變動 */
  document.addEventListener('click', function () { sync(); });
  var root = document.querySelector('.wrap') || document.body;
  var mo = new MutationObserver(sync);
  mo.observe(root, { subtree: true, attributes: true, attributeFilter: ['class', 'data-done'] });

  document.addEventListener('keydown', function (ev) {
    var li = ev.target.closest && ev.target.closest('.opts li[role="radio"]');
    if (!li) return;
    var q = li.closest('.q');
    if (!q || q.getAttribute('data-done') === '1') return;
    var k = ev.key;
    if (k !== 'Enter' && k !== ' ' && k !== 'ArrowDown' && k !== 'ArrowRight' &&
        k !== 'ArrowUp' && k !== 'ArrowLeft' && k !== 'Home' && k !== 'End') return;
    ev.preventDefault();
    var lis = opts(q);
    if (!lis.length) return;
    var idx = lis.indexOf(li);
    var target = li;
    if (k === 'ArrowDown' || k === 'ArrowRight') target = lis[(idx + 1) % lis.length];
    else if (k === 'ArrowUp' || k === 'ArrowLeft') target = lis[(idx - 1 + lis.length) % lis.length];
    else if (k === 'Home') target = lis[0];
    else if (k === 'End') target = lis[lis.length - 1];
    target.click();
    target.focus();
    sync();
  });

  sync();
})();

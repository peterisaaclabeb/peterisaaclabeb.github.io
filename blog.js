/* Blog pages: copy buttons on code blocks and spam-safe email links. */
(function () {
  'use strict';

  /* Email links are assembled at runtime to keep the address out of the page source. */
  Array.prototype.forEach.call(document.querySelectorAll('.js-email'), function (a) {
    var s = a.getAttribute('data-subject');
    a.href = 'mailto:' + a.getAttribute('data-u') + '@' + a.getAttribute('data-d') + (s ? '?subject=' + encodeURIComponent(s) : '');
  });

  /* Copy buttons. */
  if (!navigator.clipboard) return;
  Array.prototype.forEach.call(document.querySelectorAll('.article pre'), function (pre) {
    var wrap = document.createElement('div');
    wrap.className = 'code-wrap';
    pre.parentNode.insertBefore(wrap, pre);
    wrap.appendChild(pre);

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy-btn';
    btn.textContent = 'copy';
    btn.setAttribute('aria-label', 'Copy code to clipboard');
    wrap.appendChild(btn);

    var timer = 0;
    btn.addEventListener('click', function () {
      navigator.clipboard.writeText(pre.innerText.replace(/\n$/, '')).then(function () {
        btn.textContent = 'copied';
        btn.classList.add('done');
        window.clearTimeout(timer);
        timer = window.setTimeout(function () { btn.textContent = 'copy'; btn.classList.remove('done'); }, 1600);
      });
    });
  });
})();

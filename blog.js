/* Blog pages: spam-safe email links, the contents highlight, and copy buttons on code blocks. */
(function () {
  'use strict';

  /* Email links are assembled at runtime to keep the address out of the page source. */
  Array.prototype.forEach.call(document.querySelectorAll('.js-email'), function (a) {
    var s = a.getAttribute('data-subject');
    a.href = 'mailto:' + a.getAttribute('data-u') + '@' + a.getAttribute('data-d') + (s ? '?subject=' + encodeURIComponent(s) : '');
  });

  /* Contents list: highlight the section being read (shown as a sidebar on wide screens). */
  var toc = document.querySelector('.toc');
  if (toc) {
    var links = Array.prototype.slice.call(toc.querySelectorAll('a[href^="#"]'));
    var heads = links.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
    var current = null, queued = false;
    var update = function () {
      queued = false;
      var line = window.innerHeight * 0.3, active = null;
      for (var i = 0; i < heads.length; i++) {
        if (heads[i] && heads[i].getBoundingClientRect().top <= line) active = links[i];
      }
      if (active === current) return;
      if (current) current.removeAttribute('aria-current');
      if (active) {
        active.setAttribute('aria-current', 'true');
        if (toc.scrollHeight > toc.clientHeight) {  /* keep it visible inside a scrolling sidebar */
          var top = active.offsetTop;  /* the sticky sidebar is the offset parent */
          if (top < toc.scrollTop || top > toc.scrollTop + toc.clientHeight - 40) toc.scrollTop = top - toc.clientHeight / 3;
        }
      }
      current = active;
    };
    var queue = function () { if (!queued) { queued = true; window.setTimeout(update, 60); } };
    window.addEventListener('scroll', queue, { passive: true });
    window.addEventListener('resize', queue);
    update();
  }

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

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

  /* Analytics: GoatCounter counts the page view (no cookies). On a post, we also record a
     "read" once the reader reaches the end and has spent a plausible time on the page:
     at least a minute, or a quarter of the estimated read time if that's longer. */
  var endOfPost = document.querySelector('.post-footer');
  var meta = document.querySelector('.post-header .post-meta');
  if (endOfPost && 'IntersectionObserver' in window) {
    var minutes = parseInt(((meta && meta.textContent.match(/(\d+) min read/)) || [])[1], 10) || 4;
    var needMs = Math.max(60000, minutes * 60000 / 4);
    var start = Date.now(), sent = false, reachedEnd = false, waitTimer = 0;
    var send = function () {
      if (sent || !reachedEnd) return;
      var left = needMs - (Date.now() - start);
      if (left > 0) { window.clearTimeout(waitTimer); waitTimer = window.setTimeout(send, left); return; }
      if (!window.goatcounter || !window.goatcounter.count) return;
      sent = true;
      window.goatcounter.count({ path: 'read' + location.pathname, title: 'Read: ' + document.title.replace(/ \| [^|]*$/, ''), event: true });
    };
    new IntersectionObserver(function (entries, obs) {
      if (entries.some(function (e) { return e.isIntersecting; })) { reachedEnd = true; obs.disconnect(); send(); }
    }).observe(endOfPost);
  }

  /* Share: the phone's own share sheet where there is one, and a copy-link button. */
  var shareNative = document.querySelector('.share-native');
  if (shareNative && navigator.share) {
    shareNative.parentNode.hidden = false;
    shareNative.addEventListener('click', function () {
      navigator.share({ title: document.title.replace(/ \| [^|]*$/, ''), url: document.querySelector('link[rel=canonical]').href }).catch(function () {});
    });
  }
  var shareCopy = document.querySelector('.share-copy');
  if (shareCopy && navigator.clipboard) {
    shareCopy.parentNode.hidden = false;
    var copyTimer = 0;
    shareCopy.addEventListener('click', function () {
      navigator.clipboard.writeText(shareCopy.getAttribute('data-url')).then(function () {
        shareCopy.textContent = 'link copied';
        window.clearTimeout(copyTimer);
        copyTimer = window.setTimeout(function () { shareCopy.textContent = 'copy link'; }, 2000);
      });
    });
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

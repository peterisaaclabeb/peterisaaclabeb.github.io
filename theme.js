/* Light/dark theme toggle. The initial theme is set by a tiny inline script in
   each page's <head> (saved choice, else the system preference) so there is
   no flash; this file wires up the toggle button(s). */
(function () {
  'use strict';

  var root = document.documentElement;
  var KEY = 'theme';
  var system = window.matchMedia ? window.matchMedia('(prefers-color-scheme: light)') : null;

  function current() { return root.getAttribute('data-theme') === 'light' ? 'light' : 'dark'; }
  function saved() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }

  function render() {
    var next = current() === 'light' ? 'dark' : 'light';
    Array.prototype.forEach.call(document.querySelectorAll('[data-theme-toggle]'), function (btn) {
      btn.setAttribute('aria-label', 'Switch to ' + next + ' theme');
      btn.setAttribute('title', 'Switch to ' + next + ' theme');
      var label = btn.querySelector('.theme-label');
      if (label) label.textContent = next;
    });
    var meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', current() === 'light' ? '#f7f2e7' : '#0c0b09');
  }

  function apply(theme) {
    root.setAttribute('data-theme', theme);
    render();
  }

  document.addEventListener('click', function (e) {
    var btn = e.target.closest && e.target.closest('[data-theme-toggle]');
    if (!btn) return;
    var theme = current() === 'light' ? 'dark' : 'light';
    try { localStorage.setItem(KEY, theme); } catch (err) { /* private mode: still switch */ }
    apply(theme);
  });

  /* Follow the system setting live, unless the visitor picked a theme. */
  if (system) {
    var onChange = function () { if (!saved()) apply(system.matches ? 'light' : 'dark'); };
    if (system.addEventListener) system.addEventListener('change', onChange);
    else if (system.addListener) system.addListener(onChange);
  }

  render();
})();

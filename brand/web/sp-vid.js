(function(){
  if (window.self !== window.top || !('IntersectionObserver' in window)) { return; }
  function init(){
    var root = document.querySelector('.o_wblog_post_content_field');
    if (!root) { return; }
    var io = new IntersectionObserver(function(es){
      es.forEach(function(e){
        var el = e.target, on = e.isIntersecting && e.intersectionRatio >= 0.4;
        if (el.tagName === 'VIDEO') {
          if (on) { el.muted = true; var p = el.play(); if (p && p.catch) { p.catch(function(){}); } }
          else { el.pause(); }
        } else if (on && !el.getAttribute('src')) {
          el.setAttribute('src', el.getAttribute('data-sp-src'));
        } else if (el.getAttribute('src') && el.contentWindow) {
          el.contentWindow.postMessage('{"event":"command","func":"' + (on ? 'playVideo' : 'pauseVideo') + '","args":[]}', '*');
        }
      });
    }, {threshold: [0, 0.4, 0.8]});
    root.querySelectorAll('video').forEach(function(v){ v.removeAttribute('autoplay'); v.pause(); io.observe(v); });
    root.querySelectorAll('iframe[src*="youtube.com/embed"],iframe[src*="youtube-nocookie.com/embed"]').forEach(function(f){
      var u = f.getAttribute('src');
      if (u.indexOf('enablejsapi=') < 0) { u += (u.indexOf('?') < 0 ? '?' : '&') + 'enablejsapi=1'; }
      if (u.indexOf('autoplay=') < 0) { u += '&autoplay=1&mute=1'; }
      f.setAttribute('data-sp-src', u); f.removeAttribute('src'); io.observe(f);
    });
  }
  if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', init); } else { init(); }
})();

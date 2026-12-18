// The embedded Contents list (narrow screens) goes after the page's lead
// block rather than before it.
(function () {
  'use strict'
  var toc = document.querySelector('aside.toc.embedded')
  var head = document.querySelector('article.doc .rs-head')
  if (toc && head) head.parentNode.insertBefore(toc, head.nextSibling)
})();

// A bit-field diagram wider than its box opens scrolled to bit 0.
(function () {
  'use strict'
  ;[].forEach.call(document.querySelectorAll('.rs-bits-wrap'), function (wrap) {
    wrap.scrollLeft = wrap.scrollWidth
  })
})();

// Register index filter: keeps the rows whose text holds every word typed.
(function () {
  'use strict'
  var input = document.getElementById('rs-filter')
  if (!input) return
  var count = document.getElementById('rs-filter-count')
  var rows = [].slice.call(document.querySelectorAll('table.rs-index tbody tr'))
  var texts = rows.map(function (row) {
    var text = row.textContent.toLowerCase()
    return text + ' ' + text.replace(/_/g, '')
  })
  function apply () {
    var words = input.value.toLowerCase().split(/\s+/).filter(Boolean)
    var shown = 0
    rows.forEach(function (row, i) {
      var match = words.every(function (word) { return texts[i].indexOf(word) >= 0 })
      row.hidden = !match
      if (match) shown++
    })
    count.textContent = shown + ' of ' + rows.length
  }
  input.addEventListener('input', apply)
  apply()
})();

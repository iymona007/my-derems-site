(function () {
    'use strict';
    var el = document.getElementById('chart-data');
    var box = document.getElementById('charts');
    if (!el || !box) return;
    var D = JSON.parse(el.textContent);
    var T = box.dataset;
    var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
    var cut = function (s, n) { s = String(s); return s.length > n ? s.slice(0, n - 1) + '…' : s; };
    var DEFS = '<defs><linearGradient id="gBar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--accent-a)"/><stop offset="1" style="stop-color:var(--accent-b)"/></linearGradient></defs>';
    var empty = function () { return '<div class="empty-chart">' + esc(T.empty) + '</div>'; };

    function bars(target, data, max, suffix) {
        var node = document.getElementById(target);
        if (!data.length || data.every(function (d) { return !d.value; })) { node.innerHTML = empty(); return; }
        var W = 420, H = 210, L = 30, R = 6, TOP = 20, B = 30, n = data.length;
        var top = max || Math.max.apply(null, data.map(function (d) { return d.value; }).concat([1]));
        var bw = (W - L - R) / n, inner = '';
        [0, .5, 1].forEach(function (f) {
            var yy = TOP + (H - TOP - B) * (1 - f);
            inner += '<line x1="' + L + '" x2="' + (W - R) + '" y1="' + yy + '" y2="' + yy + '" stroke="currentColor" opacity=".12"/>' +
                     '<text x="' + (L - 4) + '" y="' + (yy + 4) + '" text-anchor="end">' + Math.round(top * f) + '</text>';
        });
        data.forEach(function (d, i) {
            var h = (H - TOP - B) * (d.value / top), xx = L + i * bw + bw * .18, w = bw * .64, yy = H - B - h;
            inner += '<rect class="bar" x="' + xx + '" y="' + yy + '" width="' + w + '" height="' + Math.max(h, 0) + '" rx="4"><title>' + esc(d.label) + ': ' + d.value + (suffix || '') + '</title></rect>';
            if (d.value && n <= 14) inner += '<text class="val" x="' + (xx + w / 2) + '" y="' + (yy - 4) + '" text-anchor="middle">' + d.value + '</text>';
            if (n <= 8 || i % 2 === 0) inner += '<text x="' + (xx + w / 2) + '" y="' + (H - 10) + '" text-anchor="middle">' + esc(d.label) + '</text>';
        });
        node.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img">' + DEFS + inner + '</svg>';
    }

    function hbars(target, data) {
        var node = document.getElementById(target);
        if (!data.length) { node.innerHTML = empty(); return; }
        var W = 420, rowH = 34, H = data.length * rowH + 8, labelW = 120, R = 46;
        var top = Math.max.apply(null, data.map(function (d) { return d.value; }).concat([1])), inner = '';
        data.forEach(function (d, i) {
            var yy = 4 + i * rowH, full = (W - labelW - R) * (d.value / top), part = (W - labelW - R) * ((d.extra || 0) / top);
            inner += '<text x="0" y="' + (yy + 19) + '">' + esc(cut(d.label, 16)) + '</text>' +
                     '<rect x="' + labelW + '" y="' + (yy + 6) + '" width="' + Math.max(full, 3) + '" height="18" rx="6" class="bar" style="fill:var(--accent-a);opacity:.55"/>' +
                     '<rect x="' + labelW + '" y="' + (yy + 6) + '" width="' + part + '" height="18" rx="6" class="bar2"/>' +
                     '<text class="val" x="' + (labelW + Math.max(full, 3) + 6) + '" y="' + (yy + 19) + '">' + (d.extra || 0) + '/' + d.value + '</text>';
        });
        node.innerHTML = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img">' + inner + '</svg>' +
            '<p class="small" style="margin:8px 0 0"><span style="color:#22c55e">■</span> ' + esc(T.tLearned) + ' · <span style="color:var(--accent-a)">■</span> ' + esc(T.tAll) + '</p>';
    }

    bars('chartAccuracy', D.accuracy, 100, '%');
    bars('chartStudy', D.study, 0, ' ' + (T.unitMin || ''));
    hbars('chartLangs', D.languages);
})();

(function () {
    'use strict';
    // "Hozirgi vaqt" — sana va soatni hozirgiga o'rnatadi
    var now = document.getElementById('gNow'), d = document.getElementById('id_date'), t = document.getElementById('id_time');
    if (now && d && t) {
        now.addEventListener('click', function () {
            var n = new Date(), p = function (x) { return String(x).padStart(2, '0'); };
            d.value = n.getFullYear() + '-' + p(n.getMonth() + 1) + '-' + p(n.getDate());
            t.value = p(n.getHours()) + ':' + p(n.getMinutes());
        });
    }

    // Rasmlar: bir necha marta tanlash mumkin, tanlanganlarni ko'rib chiqib, keraksizini olib tashlash mumkin
    var input = document.getElementById('id_images'), box = document.getElementById('gPreview');
    if (!input || !box) return;
    var files = [];
    var key = function (f) { return f.name + '|' + f.size + '|' + f.lastModified; };
    function draw() {
        box.innerHTML = '';
        files.forEach(function (f, i) {
            var w = document.createElement('div'), img = new Image(), x = document.createElement('button');
            w.className = 'g-thumb new'; img.alt = ''; img.src = URL.createObjectURL(f);
            x.type = 'button'; x.className = 'g-x'; x.textContent = '✕'; x.setAttribute('aria-label', 'x');
            x.addEventListener('click', function () { URL.revokeObjectURL(img.src); files.splice(i, 1); sync(); });
            w.appendChild(img); w.appendChild(x); box.appendChild(w);
        });
    }
    function sync() {
        try {
            var dt = new DataTransfer();
            files.forEach(function (f) { dt.items.add(f); });
            input.files = dt.files;
        } catch (e) { /* eski brauzer: tanlangan fayllar o'zgarmaydi */ }
        draw();
    }
    input.addEventListener('change', function () {
        var have = {};
        files.forEach(function (f) { have[key(f)] = 1; });
        [].forEach.call(input.files, function (f) { if (!have[key(f)]) { files.push(f); have[key(f)] = 1; } });
        sync();
    });
})();

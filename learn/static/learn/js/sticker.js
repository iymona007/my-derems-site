(function () {
    'use strict';
    var form = document.getElementById('stkForm');
    if (!form) return;
    var $ = function (s) { return form.querySelector(s); };
    var pv = document.getElementById('stkPreview'), txt = document.getElementById('stkText'), img = document.getElementById('stkImg');
    var inText = $('#id_text'), font = $('#id_font'), col = $('#id_text_color'), size = $('#id_font_size');
    var x = $('#id_text_x'), y = $('#id_text_y'), file = $('#id_image'), rm = $('#removeImage');
    var origBg = img.style.backgroundImage || '';
    txt.setAttribute('data-ph', inText.getAttribute('placeholder') || '');
    txt.tabIndex = 0;

    function setClass(prefix, value) {
        [].slice.call(pv.classList).forEach(function (c) { if (c.indexOf(prefix) === 0) pv.classList.remove(c); });
        pv.classList.add(prefix + value);
    }
    function sync() {
        pv.style.setProperty('--fs', size.value);
        pv.style.setProperty('--x', x.value);
        pv.style.setProperty('--y', y.value);
        pv.style.setProperty('--tc', col.value);
        txt.textContent = inText.value;
        setClass('f-', font.value);
        var c = form.querySelector('input[name=color]:checked');
        if (c) setClass('sticky-', c.value);
        $('#o_size').textContent = size.value;
        $('#o_x').textContent = x.value + '%';
        $('#o_y').textContent = y.value + '%';
        var hasImg = !img.hidden && img.style.backgroundImage;
        pv.classList.toggle('has-img', !!hasImg);
    }
    ['input', 'change'].forEach(function (ev) {
        [inText, font, col, size, x, y].forEach(function (el) { el.addEventListener(ev, sync); });
    });
    [].forEach.call(form.querySelectorAll('input[name=color]'), function (r) { r.addEventListener('change', sync); });

    file.addEventListener('change', function () {
        var f = file.files[0];
        if (!f) return;
        img.style.backgroundImage = "url('" + URL.createObjectURL(f) + "')";
        img.hidden = false;
        if (rm) rm.checked = false;
        sync();
    });
    if (rm) {
        rm.addEventListener('change', function () {
            if (rm.checked) { img.hidden = true; }
            else if (origBg || (file.files && file.files[0])) { img.hidden = false; }
            sync();
        });
    }

    // Matnni surib joylashtirish (sichqoncha va barmoq)
    var dragging = false;
    function moveTo(e) {
        var r = pv.getBoundingClientRect();
        var nx = Math.max(0, Math.min(100, Math.round((e.clientX - r.left) / r.width * 100)));
        var ny = Math.max(0, Math.min(100, Math.round((e.clientY - r.top) / r.height * 100)));
        x.value = nx; y.value = ny; sync();
    }
    txt.addEventListener('pointerdown', function (e) {
        dragging = true; txt.classList.add('drag');
        txt.setPointerCapture(e.pointerId); e.preventDefault();
    });
    txt.addEventListener('pointermove', function (e) { if (dragging) moveTo(e); });
    function stop() { dragging = false; txt.classList.remove('drag'); }
    txt.addEventListener('pointerup', stop);
    txt.addEventListener('pointercancel', stop);
    txt.addEventListener('keydown', function (e) {
        var d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key];
        if (!d) return;
        e.preventDefault();
        x.value = Math.max(0, Math.min(100, +x.value + d[0]));
        y.value = Math.max(0, Math.min(100, +y.value + d[1]));
        sync();
    });
    $('#centerBtn').addEventListener('click', function () { x.value = 50; y.value = 50; sync(); });
    sync();
})();

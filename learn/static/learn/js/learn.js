(function () {
    'use strict';
    var $ = function (s, r) { return (r || document).querySelector(s); };
    var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };

    function csrfToken() {
        var m = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
        if (m) return decodeURIComponent(m[1]);
        var i = $('input[name=csrfmiddlewaretoken]');
        return i ? i.value : '';
    }
    window.LearnCsrf = csrfToken;

    // ---- Ochiladigan menyular: bittasi ochilsa boshqasi yopiladi, tashqariga bosilsa yopiladi ----
    var menus = $$('details.dd');
    menus.forEach(function (d) {
        d.addEventListener('toggle', function () {
            if (d.open) menus.forEach(function (o) { if (o !== d) o.open = false; });
        });
    });
    document.addEventListener('click', function (e) {
        menus.forEach(function (d) { if (d.open && !d.contains(e.target)) d.open = false; });
    });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') menus.forEach(function (d) { d.open = false; });
    });

    // ---- Bildirishnomalarni o'qilgan qilish ----
    var mark = $('#markRead');
    if (mark) {
        mark.addEventListener('click', function () {
            var url = mark.closest('[data-read-url]').getAttribute('data-read-url');
            fetch(url, { method: 'POST', credentials: 'same-origin', headers: { 'X-CSRFToken': csrfToken() } })
                .then(function () {
                    var c = $('#bellCount'); if (c) c.remove();
                    $$('.dd-note.unread').forEach(function (n) { n.classList.remove('unread'); });
                    mark.remove();
                });
        });
    }

    // ---- Til qo'shish: bayroq tanlansa til nomi avtomatik yoziladi ----
    var flagGrid = $('#flagGrid');
    if (flagGrid) {
        var form = flagGrid.closest('form');
        var flagInput = $('input[name=flag]', form), nameInput = $('input[name=name]', form);
        var auto = nameInput.value === '' ? '' : null;
        $$('input[name=flag_pick]', flagGrid).forEach(function (r) {
            r.addEventListener('change', function () {
                flagInput.value = r.value;
                var label = r.getAttribute('data-name');
                if (label && (nameInput.value === '' || nameInput.value === auto)) { nameInput.value = label; auto = label; }
            });
        });
        flagInput.addEventListener('input', function () {
            $$('input[name=flag_pick]', flagGrid).forEach(function (r) { r.checked = (r.value === flagInput.value.trim()); });
        });
    }

    // ---- So'z kartochkalari: "+ Yana kartochka", o'chirish, raqamlash ----
    var rows = $('#wordRows'), tpl = $('#wordTpl');
    if (rows && tpl) {
        var renumber = function () {
            $$('.word-row', rows).forEach(function (r, i) { $('.no', r).textContent = i + 1; });
        };
        var addRow = function () {
            if (rows.children.length >= 50) return;
            var node = tpl.content.firstElementChild.cloneNode(true);
            rows.appendChild(node);
            renumber();
            $('input', node).focus();
            node.scrollIntoView({ behavior: 'smooth', block: 'center' });
        };
        $('#addRow').addEventListener('click', addRow);
        rows.addEventListener('click', function (e) {
            var del = e.target.closest('.row-del');
            if (!del) return;
            var row = del.closest('.word-row');
            if (rows.children.length > 1) { row.remove(); renumber(); }
            else { $$('input, textarea', row).forEach(function (i) { i.value = ''; }); row.classList.remove('bad'); }
        });
        renumber();
    }

    // ---- Sticker: bosilganda katta ochiladi ----
    var pop = $('#stickyPop');
    if (pop) {
        var body = $('#stickyPopBody');
        var close = function () { pop.hidden = true; body.innerHTML = ''; };
        var open = function (el) {
            body.innerHTML = '';
            var copy = el.cloneNode(true);
            copy.removeAttribute('data-sticky-open'); copy.removeAttribute('tabindex'); copy.removeAttribute('role');
            body.appendChild(copy);
            pop.hidden = false;
        };
        document.addEventListener('click', function (e) {
            var s = e.target.closest('[data-sticky-open]');
            if (s) open(s);
            else if (e.target === pop) close();
        });
        document.addEventListener('keydown', function (e) {
            var s = e.target.closest && e.target.closest('[data-sticky-open]');
            if (s && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); open(s); }
            if (e.key === 'Escape' && !pop.hidden) close();
        });
        $('#stickyPopClose').addEventListener('click', close);
    }

    // ---- O'rganish vaqti: sahifa ko'rinib turgan va foydalanuvchi faol bo'lsa, har 15 soniyada ----
    if ($('.learn-top')) {
        var lastActive = Date.now();
        ['pointerdown', 'keydown', 'scroll', 'touchstart'].forEach(function (ev) {
            window.addEventListener(ev, function () { lastActive = Date.now(); }, { passive: true });
        });
        setInterval(function () {
            if (document.hidden || Date.now() - lastActive > 60000) return;
            fetch('/learn/heartbeat/', { method: 'POST', credentials: 'same-origin', headers: { 'X-CSRFToken': csrfToken() } }).catch(function () {});
        }, 15000);
    }
})();

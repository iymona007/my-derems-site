(function () {
    'use strict';
    var $ = function (s, r) { return (r || document).querySelector(s); };

    // "+ Duo qo'shish": forma shu sahifada ochiladi (JS bo'lmasa — alohida sahifaga o'tadi)
    var toggle = $('#duaAddToggle'), panel = $('#duaAddPanel');
    if (toggle && panel) {
        var setOpen = function (open) {
            panel.hidden = !open;
            if (open) {
                panel.scrollIntoView({ behavior: 'smooth', block: 'start' });
                var first = $('input[type=text]', panel);
                if (first) setTimeout(function () { first.focus({ preventScroll: true }); }, 250);
            }
        };
        toggle.addEventListener('click', function (e) { e.preventDefault(); setOpen(panel.hidden); });
        var cancel = $('#duaAddCancel');
        if (cancel) cancel.addEventListener('click', function () { setOpen(false); });
        if (location.hash === '#add') setOpen(true);
    }

    // Nusxalash
    function copyText(text) {
        if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(text);
        return new Promise(function (resolve, reject) {
            var t = document.createElement('textarea');
            t.value = text; t.setAttribute('readonly', ''); t.style.cssText = 'position:fixed;top:0;left:0;opacity:0';
            document.body.appendChild(t); t.select();
            try { document.execCommand('copy') ? resolve() : reject(); } catch (e) { reject(e); }
            document.body.removeChild(t);
        });
    }
    document.addEventListener('click', function (e) {
        var btn = e.target.closest('.dua-copy');
        if (!btn) return;
        var card = btn.closest('.dua-card');
        var parts = [].slice.call(card.querySelectorAll('.dua-title,.dua-purpose,.dua-ar,.dua-read,.dua-mean,.dua-src'))
            .map(function (n) { return n.innerText.trim(); }).filter(Boolean);
        copyText(parts.join('\n\n')).then(function () {
            var old = btn.textContent;
            btn.textContent = '✓'; btn.classList.add('done'); btn.setAttribute('title', btn.getAttribute('data-copied'));
            setTimeout(function () { btn.textContent = old; btn.classList.remove('done'); }, 1600);
        });
    });

    // Sevimlilarga qo'shish / olib tashlash (sahifa yangilanmaydi)
    document.addEventListener('submit', function (e) {
        var form = e.target.closest('.fav-form');
        if (!form || !window.fetch) return;
        e.preventDefault();
        var btn = $('.dua-fav', form);
        fetch(form.action, { method: 'POST', body: new FormData(form), credentials: 'same-origin', headers: { 'X-Requested-With': 'fetch' } })
            .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
            .then(function (d) {
                btn.classList.toggle('on', d.favorite);
                btn.setAttribute('aria-pressed', d.favorite ? 'true' : 'false');
                btn.textContent = d.favorite ? '❤️' : '🤍';
                btn.setAttribute('title', btn.getAttribute(d.favorite ? 'data-t-remove' : 'data-t-add'));
                var count = $('#favCount');
                if (count) { count.textContent = d.total; count.hidden = !d.total; }
                var list = form.closest('.dua-list[data-favorites]');
                if (list && !d.favorite) {
                    var card = form.closest('.dua-card');
                    card.classList.add('removing');
                    setTimeout(function () { card.remove(); }, 300);
                }
            })
            .catch(function () { form.submit(); });
    });
})();

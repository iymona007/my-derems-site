(function () {
    // Yulduzlar
    var sky = document.getElementById('sky');
    if (sky) {
        for (var i = 0; i < 80; i++) {
            var s = document.createElement('i');
            var size = Math.random() * 2 + 1;
            s.style.left = Math.random() * 100 + '%';
            s.style.top = Math.random() * 100 + '%';
            s.style.width = s.style.height = size + 'px';
            s.style.animationDelay = (Math.random() * 4) + 's';
            s.style.animationDuration = (3 + Math.random() * 4) + 's';
            sky.appendChild(s);
        }
    }

    // Mobil yon panel
    var toggle = document.getElementById('menuToggle');
    var side = document.getElementById('sidebar');
    var overlay = document.getElementById('sideOverlay');
    function setSide(open) {
        if (!side) { return; }
        side.classList.toggle('open', open);
        if (overlay) { overlay.classList.toggle('open', open); }
    }
    if (toggle) { toggle.addEventListener('click', function () { setSide(!side.classList.contains('open')); }); }
    if (overlay) { overlay.addEventListener('click', function () { setSide(false); }); }

    // Xabarlar 5 soniyadan keyin yo'qoladi
    var alerts = document.querySelectorAll('.alert');
    if (alerts.length) {
        setTimeout(function () {
            alerts.forEach(function (a) { a.style.transition = 'opacity .5s'; a.style.opacity = '0'; });
            setTimeout(function () { alerts.forEach(function (a) { a.remove(); }); }, 600);
        }, 5000);
    }

    // O'chirishdan oldin tasdiqlash (data-confirm)
    document.querySelectorAll('form[data-confirm]').forEach(function (f) {
        f.addEventListener('submit', function (e) {
            if (!window.confirm(f.getAttribute('data-confirm'))) { e.preventDefault(); }
        });
    });

    // Yuklanadigan rasmlarni oldindan ko'rish
    var fileInput = document.querySelector('input[type=file][multiple]');
    var preview = document.getElementById('preview');
    var albumRows = document.getElementById('albumRows');
    if (fileInput && preview) {
        fileInput.addEventListener('change', function () {
            preview.innerHTML = '';
            Array.prototype.forEach.call(fileInput.files, function (f) {
                if (!f.type || f.type.indexOf('image/') !== 0) { return; }
                var img = document.createElement('img');
                img.src = URL.createObjectURL(f);
                preview.appendChild(img);
            });
        });
    }

    // Albom: har bir rasm uchun alohida tavsif va sana
    if (fileInput && albumRows) {
        fileInput.addEventListener('change', function () {
            albumRows.innerHTML = '';
            var common = document.querySelector('input[name=date]');
            var ph = albumRows.getAttribute('data-ph-caption') || '';
            Array.prototype.forEach.call(fileInput.files, function (f) {
                if (!f.type || f.type.indexOf('image/') !== 0) { return; }
                var row = document.createElement('div');
                row.className = 'album-row';
                var img = document.createElement('img');
                img.src = URL.createObjectURL(f);
                var cap = document.createElement('input');
                cap.type = 'text'; cap.name = 'captions'; cap.maxLength = 200; cap.placeholder = ph;
                var d = document.createElement('input');
                d.type = 'date'; d.name = 'dates'; d.value = common ? common.value : '';
                row.appendChild(img); row.appendChild(cap); row.appendChild(d);
                albumRows.appendChild(row);
            });
        });
    }

    // O'tmish formasi: sana yoki yil maydonini ko'rsatish
    var pastForm = document.getElementById('pastForm');
    if (pastForm) {
        var sync = function () {
            var checked = pastForm.querySelector('input[name=kind]:checked');
            var kind = checked ? checked.value : 'date';
            pastForm.querySelectorAll('[data-kind]').forEach(function (el) {
                el.style.display = el.getAttribute('data-kind') === kind ? '' : 'none';
            });
        };
        pastForm.querySelectorAll('input[name=kind]').forEach(function (r) { r.addEventListener('change', sync); });
        sync();
    }

    // Orzu formasi: "Duolar" tugmasi — duoni tavsifga qo'shish
    var openBtn = document.getElementById('openDuas');
    var modal = document.getElementById('duaModal');
    var dataEl = document.getElementById('duas-data');
    var desc = document.getElementById('id_description');
    if (openBtn && modal && dataEl && desc) {
        var duas = JSON.parse(dataEl.textContent);
        var list = document.getElementById('duaList');
        duas.forEach(function (d) {
            var b = document.createElement('button');
            b.type = 'button';
            b.className = 'dua-pick';
            var t = document.createElement('b');
            t.textContent = d.title;
            b.appendChild(t);
            if (d.arabic) {
                var ar = document.createElement('span');
                ar.className = 'ar';
                ar.textContent = d.arabic;
                b.appendChild(ar);
            }
            b.addEventListener('click', function () {
                var start = desc.selectionStart;
                var end = desc.selectionEnd;
                if (typeof start !== 'number') { start = end = desc.value.length; }
                var before = desc.value.slice(0, start);
                var after = desc.value.slice(end);
                var glue = before && !/\n\n$/.test(before) ? (/\n$/.test(before) ? '\n' : '\n\n') : '';
                var ins = glue + d.text + '\n';
                desc.value = before + ins + after;
                var pos = (before + ins).length;
                desc.focus();
                desc.setSelectionRange(pos, pos);
                b.classList.add('added');
            });
            list.appendChild(b);
        });
        var close = function () { modal.hidden = true; };
        openBtn.addEventListener('click', function () { modal.hidden = false; });
        document.getElementById('closeDuas').addEventListener('click', close);
        modal.addEventListener('click', function (e) { if (e.target === modal) { close(); } });
    }



    // Orzu formasi: "Maslahat" tugmasi — maslahatni tavsifga qo'shish
    var advBtn = document.getElementById('openAdvice');
    var advModal = document.getElementById('adviceModal');
    var advDesc = document.getElementById('id_description');
    if (advBtn && advModal && advDesc) {
        var insertText = function (text) {
            var start = advDesc.selectionStart, end = advDesc.selectionEnd;
            if (typeof start !== 'number') { start = end = advDesc.value.length; }
            var before = advDesc.value.slice(0, start), after = advDesc.value.slice(end);
            var glue = before && !/\n\n$/.test(before) ? (/\n$/.test(before) ? '\n' : '\n\n') : '';
            var ins = glue + text + '\n';
            advDesc.value = before + ins + after;
            var pos = (before + ins).length;
            advDesc.focus();
            advDesc.setSelectionRange(pos, pos);
        };
        var advClose = function () { advModal.hidden = true; };
        advBtn.addEventListener('click', function () { advModal.hidden = false; });
        document.getElementById('closeAdvice').addEventListener('click', advClose);
        advModal.addEventListener('click', function (e) { if (e.target === advModal) { advClose(); } });
        Array.prototype.forEach.call(advModal.querySelectorAll('.advice-pick'), function (b) {
            b.addEventListener('click', function () { insertText(b.getAttribute('data-text')); b.classList.add('added'); });
        });
        document.getElementById('adviceAll').addEventListener('click', function () {
            var lines = [this.getAttribute('data-intro')];
            Array.prototype.forEach.call(advModal.querySelectorAll('.advice-pick'), function (b, i) {
                lines.push(b.getAttribute('data-text'));
            });
            insertText(lines.join('\n'));
            Array.prototype.forEach.call(advModal.querySelectorAll('.advice-pick'), function (b) { b.classList.add('added'); });
            advClose();
        });
    }

    // Orzu formasi: odatlar (+ qo'shish, ✕ olib tashlash)
    var habitRows = document.getElementById('habitRows');
    var habitTpl = document.getElementById('habitTpl');
    if (habitRows && habitTpl) {
        var addHabitRow = function (after) {
            if (habitRows.children.length >= 30) return;
            var node = habitTpl.content.firstElementChild.cloneNode(true);
            if (after) { after.insertAdjacentElement('afterend', node); } else { habitRows.appendChild(node); }
            node.querySelector('input[name=habit_title]').focus();
        };
        habitRows.addEventListener('click', function (e) {
            var btn = e.target.closest('button');
            if (!btn) return;
            var row = btn.closest('.habit-row');
            if (btn.classList.contains('habit-add')) {
                addHabitRow(row);
            } else if (btn.classList.contains('habit-del')) {
                if (habitRows.children.length > 1) { row.remove(); }
                else { row.querySelector('input[name=habit_title]').value = ''; }
            }
        });
        habitRows.addEventListener('keydown', function (e) {
            if (e.key === 'Enter' && e.target.name === 'habit_title') {
                e.preventDefault();
                addHabitRow(e.target.closest('.habit-row'));
            }
        });
    }

    // Odatlar sahifasi: "Qildim / Qilmadim" sahifani yangilamasdan saqlanadi
    var refreshHabitTotals = function () {
        var done = 0, all = 0;
        document.querySelectorAll('.habit-card').forEach(function (c) {
            done += parseInt(c.querySelector('.js-done').textContent, 10) || 0;
            all += parseInt(c.querySelector('.js-total').textContent, 10) || 0;
        });
        var d = document.getElementById('habitTotalDone'), bar = document.getElementById('habitTotalBar');
        if (d) d.textContent = done;
        if (bar) bar.style.width = (all ? Math.round(done * 100 / all) : 0) + '%';
    };
    document.querySelectorAll('.habit-mark').forEach(function (form) {
        form.addEventListener('submit', function (e) {
            var btn = e.submitter;
            if (!btn || !window.fetch) return;  // eski brauzer: oddiy yuborish
            e.preventDefault();
            var fd = new FormData(form);
            fd.set('status', btn.value);
            fetch(form.action, {
                method: 'POST', body: fd, credentials: 'same-origin',
                headers: { 'X-Requested-With': 'fetch' }
            }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
              .then(function (d) {
                  form.closest('.habit').setAttribute('data-status', d.status || '');
                  var card = form.closest('.habit-card');
                  card.querySelector('.js-done').textContent = d.dream_done;
                  card.querySelector('.js-bar').style.width = d.percent + '%';
                  refreshHabitTotals();
              }).catch(function () { window.location.reload(); });
        });
    });

    // Sozlamalar: til va rang tanlanganda butun sahifa darhol o'zgaradi
    var settingsForm = document.getElementById('settingsForm');
    if (settingsForm) {
        var csrf = settingsForm.querySelector('input[name=csrfmiddlewaretoken]');
        var langSel = settingsForm.querySelector('select[name=language]');
        if (langSel) {
            langSel.addEventListener('change', function () {
                var url = settingsForm.getAttribute('data-lang-url').replace('LANG', encodeURIComponent(langSel.value));
                window.location.href = url + '?next=' + encodeURIComponent(window.location.pathname);
            });
        }
        // O'z rasmini fon qilish: yuklanadi va sayt ranglari rasmdan olinadi
        var bgFile = document.getElementById('bgFile');
        if (bgFile) {
            var bgMsg = document.getElementById('bgMsg');
            var ownSwatch = document.getElementById('ownSwatch');
            var bgRemove = document.getElementById('bgRemove');
            var customStyle = document.getElementById('customBg');
            var post = function (url, body) {
                return fetch(url, { method: 'POST', body: body, credentials: 'same-origin',
                                    headers: { 'X-CSRFToken': csrf ? csrf.value : '' } });
            };
            document.getElementById('bgPick').addEventListener('click', function () { bgFile.click(); });
            bgFile.addEventListener('change', function () {
                var file = bgFile.files[0];
                if (!file) return;
                var fd = new FormData();
                fd.append('background', file);
                bgMsg.textContent = settingsForm.getAttribute('data-bg-loading');
                post(settingsForm.getAttribute('data-bg-url'), fd)
                    .then(function (r) { return r.json().then(function (d) { return { ok: r.ok, d: d }; }); })
                    .then(function (res) {
                        if (!res.ok || !res.d.ok) { bgMsg.textContent = (res.d && res.d.error) || '⚠️'; return; }
                        customStyle.textContent = res.d.css;
                        document.body.setAttribute('data-theme', 'custom');
                        ownSwatch.hidden = false;
                        ownSwatch.querySelector('input').checked = true;
                        bgRemove.hidden = false;
                        bgMsg.textContent = res.d.message;
                    })
                    .catch(function () { bgMsg.textContent = '⚠️'; });
                bgFile.value = '';
            });
            bgRemove.addEventListener('click', function () {
                post(settingsForm.getAttribute('data-bg-remove-url'), new FormData())
                    .then(function (r) { return r.json(); })
                    .then(function () {
                        customStyle.textContent = '';
                        if (document.body.getAttribute('data-theme') === 'custom') {
                            document.body.setAttribute('data-theme', 'night');
                            var night = settingsForm.querySelector('input[name=theme][value=night]');
                            if (night) night.checked = true;
                        }
                        ownSwatch.hidden = true;
                        ownSwatch.querySelector('input').checked = false;
                        bgRemove.hidden = true;
                        bgMsg.textContent = '';
                    });
            });
        }

        settingsForm.querySelectorAll('#themeSwatches input[type=radio]').forEach(function (r) {
            r.addEventListener('change', function () {
                document.body.setAttribute('data-theme', r.value);
                var url = settingsForm.getAttribute('data-theme-url').replace('THEME', encodeURIComponent(r.value));
                try {
                    fetch(url, {
                        method: 'POST',
                        credentials: 'same-origin',
                        headers: { 'X-CSRFToken': csrf ? csrf.value : '' }
                    });
                } catch (e) { /* "Saqlash" tugmasi baribir saqlaydi */ }
            });
        });
    }

    // Rasmni kattalashtirish
    document.querySelectorAll('.gallery img, .masonry img, .mosaic img').forEach(function (img) {
        img.addEventListener('click', function () {
            var box = document.createElement('div');
            box.className = 'lightbox';
            var big = document.createElement('img');
            big.src = img.src;
            box.appendChild(big);
            box.addEventListener('click', function () { box.remove(); });
            document.body.appendChild(box);
        });
    });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            var lb = document.querySelector('.lightbox');
            if (lb) { lb.remove(); }
            if (modal) { modal.hidden = true; }
        }
    });
})();

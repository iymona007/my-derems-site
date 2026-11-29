(function () {
    'use strict';
    var app = document.getElementById('testApp');
    if (!app) return;
    var $ = function (s) { return app.querySelector(s); };
    var D = app.dataset;
    var st = { id: 0, mode: '', qs: [], i: 0, score: 0, answered: false, busy: false };

    function post(url, data) {
        return fetch(url, {
            method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-CSRFToken': window.LearnCsrf() },
            body: JSON.stringify(data || {})
        }).then(function (r) { return r.json().then(function (d) { d._status = r.status; return d; }); });
    }
    function withId(url, id) { return url.replace('/0/', '/' + id + '/'); }
    function show(el, on) { el.hidden = !on; }

    var els = {
        setup: $('#testSetup'), run: $('#testRun'), err: $('#setupError'), word: $('#qWord'), opts: $('#qOpts'),
        written: $('#qWritten'), input: $('#qInput'), fb: $('#qFeedback'), action: $('#qAction'),
        bar: $('#qBar'), count: $('#qCount'), score: $('#qScore')
    };

    $('#startBtn').addEventListener('click', function () {
        var btn = this;
        var mode = (app.querySelector('input[name=mode]:checked') || {}).value;
        btn.disabled = true; show(els.err, false);
        post(D.startUrl, { mode: mode, count: $('#tCount').value, scope: $('#tScope').value }).then(function (d) {
            btn.disabled = false;
            if (!d.ok) { els.err.textContent = d.error || D.tError; show(els.err, true); return; }
            st = { id: d.test_id, mode: d.mode, qs: d.questions, i: 0, score: 0, answered: false, busy: false };
            show(els.setup, false); show(els.run, true);
            render();
        }).catch(function () { btn.disabled = false; els.err.textContent = D.tError; show(els.err, true); });
    });

    function render() {
        var q = st.qs[st.i], total = st.qs.length;
        st.answered = false; st.busy = false;
        els.word.textContent = q.word;
        els.count.textContent = D.tQuestion + ' ' + (st.i + 1) + '/' + total;
        els.score.textContent = D.tScore + ': ' + st.score;
        els.bar.style.width = (st.i / total * 100) + '%';
        els.fb.textContent = ''; els.fb.className = 'feedback';
        if (st.mode === 'choice') {
            show(els.written, false); show(els.opts, true); show(els.action, false);
            els.opts.innerHTML = '';
            q.options.forEach(function (o) {
                var b = document.createElement('button');
                b.type = 'button'; b.className = 'opt'; b.textContent = o;
                b.addEventListener('click', function () { answer(o, b); });
                els.opts.appendChild(b);
            });
        } else {
            show(els.opts, false); show(els.written, true); show(els.action, true);
            els.input.value = ''; els.input.className = ''; els.input.disabled = false;
            els.input.placeholder = D.tPlaceholder;
            els.action.textContent = D.tCheck;
            els.input.focus();
        }
    }

    function answer(text, btn) {
        if (st.answered || st.busy) return;
        if (st.mode === 'written' && !text.trim()) { els.input.focus(); return; }
        st.busy = true;
        post(withId(D.answerUrl, st.id), { i: st.i, answer: text }).then(function (d) {
            if (!d.ok) { st.busy = false; els.fb.textContent = D.tError; els.fb.className = 'feedback bad'; return; }
            st.answered = true; st.busy = false;
            if (d.correct) st.score++;
            els.score.textContent = D.tScore + ': ' + st.score;
            if (st.mode === 'choice') {
                [].forEach.call(els.opts.children, function (b) {
                    b.disabled = true;
                    if (b.textContent === d.right) b.classList.add('ok');
                });
                if (!d.correct && btn) btn.classList.add('bad');
            } else {
                els.input.disabled = true;
                els.input.className = d.correct ? 'ok' : 'bad';
            }
            els.fb.className = 'feedback ' + (d.correct ? 'ok' : 'bad');
            els.fb.textContent = d.correct ? '✅ ' + D.tCorrect : '❌ ' + D.tWrong + ' ' + D.tRight + ' ' + d.right;
            var last = st.i === st.qs.length - 1;
            show(els.action, true);
            els.action.textContent = last ? D.tFinish : D.tNext;
            els.action.focus();
        }).catch(function () { st.busy = false; els.fb.textContent = D.tError; els.fb.className = 'feedback bad'; });
    }

    function next() {
        if (st.i < st.qs.length - 1) { st.i++; render(); return; }
        els.bar.style.width = '100%';
        els.action.disabled = true;
        post(withId(D.finishUrl, st.id)).then(function (d) {
            if (d.ok && d.url) window.location.href = d.url;
            else window.location.reload();
        }).catch(function () { els.action.disabled = false; els.fb.textContent = D.tError; els.fb.className = 'feedback bad'; });
    }

    els.action.addEventListener('click', function () {
        if (st.answered) next();
        else if (st.mode === 'written') answer(els.input.value, null);
    });
    els.input.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') { e.preventDefault(); if (st.answered) next(); else answer(els.input.value, null); }
    });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' && st.answered && !els.run.hidden && document.activeElement !== els.action) { e.preventDefault(); next(); }
    });
})();

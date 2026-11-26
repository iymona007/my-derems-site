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

    // Mobil menyu
    var toggle = document.getElementById('menuToggle');
    var nav = document.getElementById('navLinks');
    if (toggle && nav) {
        toggle.addEventListener('click', function () { nav.classList.toggle('open'); });
    }

    // Xabarlar 5 soniyadan keyin yo'qoladi
    var alerts = document.querySelectorAll('.alert');
    if (alerts.length) {
        setTimeout(function () {
            alerts.forEach(function (a) { a.style.transition = 'opacity .5s'; a.style.opacity = '0'; });
            setTimeout(function () { alerts.forEach(function (a) { a.remove(); }); }, 600);
        }, 5000);
    }

    // Yuklanadigan rasmlarni oldindan ko'rish
    var fileInput = document.querySelector('input[type=file][multiple]');
    var preview = document.getElementById('preview');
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

    // Galereyani kattalashtirish
    document.querySelectorAll('.gallery img').forEach(function (img) {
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
        }
    });
})();

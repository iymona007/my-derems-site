# DREAMS — to'liq ishlaydigan versiya

## Kompyuteringizda ishga tushirish
- **Windows:** `start.bat` ni ikki marta bosing
- **Mac/Linux:** `./start.sh`

Keyin brauzerda http://127.0.0.1:8000 ni oching. Admin uchun: `python manage.py createsuperuser`.

(Qo'lda: `pip install -r requirements.txt`, `python manage.py migrate`, `python manage.py seed_missions`, `python manage.py runserver`)

## Yangi imkoniyatlar
- Yon panel (ikonka + sahifa nomi), mobil telefonda ☰ tugmasi bilan ochiladi
- Orzu qo'shishda: sana, "🤲 Duolar" tugmasi (duoni tavsifga qo'shadi), ixtiyoriy Bismillah, o'z turkumini yozish (bosh sahifada tugma bo'lib chiqadi)
- Duolar sahifasida foydalanuvchilar o'z duolarini qo'sha oladi
- 🕰️ O'tmish: aniq sana yoki butun bir yil uchun xotira (matn + xohlagancha rasm)
- 🖼️ Albom: xohlagancha rasm, har biriga tavsif va sana, yonma-yon (masonry) ko'rinish
- ⚙️ Sozlamalar: til (O'zbekcha / English / Русский), mavzu (tungi / yorug'), standart ko'rinish, standart Bismillah

## Nimalar ishlaydi
- Ro'yxatdan o'tish, kirish, chiqish
- Lenta: qidiruv, turkum/bosqich/kayfiyat filtrlari, sahifalash
- Orzu qo'shish / tahrirlash / o'chirish, bir nechta rasm (10 tagacha, 5 MB gacha), ko'rinish (hamma / faqat men)
- Orzu sahifasi: galereya, like, izohlar
- Profil (avatar, bio) va profilni tahrirlash
- Universe: XP/daraja, kunlik Sirli eshik, Orzu shishasi (yangi orzu +20 XP, amalga oshgan +100 XP)

## Render'da
- Build Command: `./build.sh`, Start Command: `gunicorn dreams_project.wsgi`
- Environment: `SECRET_KEY` (majburiy), `DATABASE_URL` (Postgres bo'lsa)
- Yuklangan rasmlar Render'ning bepul rejasida qayta ishga tushganda o'chib ketadi.
  Doimiy saqlash uchun Render Disk ulang va `MEDIA_ROOT` ni shu disk yo'liga qo'ying
  (masalan `/var/data/media`).

## Yangilanishlar (til, rang, xotira, duolar)
- **Til:** EN / RU / UZ bosilganda butun sayt (Eshik, Shishalar, kirish va ro'yxatdan o'tish sahifalari, forma placeholder'lari, xato xabarlari, daraja va missiya nomlari) tanlangan tilga o'tadi. Sozlamalarda tilni tanlash ham sahifani darhol o'zgartiradi. Yangi matn qo'shsangiz `dreams/translations.py` ga (uz, en, ru) qatorini qo'shing.
- **Rang:** Sozlamalarda 8 ta rang doirasi bor (Tungi, Yorug', Okean, O'rmon, Pushti, Quyosh, Qizil, Firuza). Bosilganda butun sahifa darhol shu rangga o'tadi va saqlanadi. Yangi rang qo'shish: `choices.py` → `THEMES`, `style.css` ichida `body[data-theme="..."]` bloki va `.swatch[data-v="..."] .dot`.
- **Xotira qo'shish:** saqlashda xato bo'lsa, bosh sahifaga chiqib ketmasdan formada qoladi va xabar ko'rsatadi (xato Render Logs'da yoziladi).
- **Duolar tugmasi:** orzu qo'shishdagi "Duolar" ro'yxatining birinchi bandi — Bismillah.
- Yangilashdan keyin: `python manage.py migrate` (0004_more_themes).
- **Odatlar:** orzu qo'shish/tahrirlash formasida "🔁 Odatlar" bo'limi bor, har qator yonidagi ＋ bosilsa yangi odat qatori qo'shiladi (Enter ham ishlaydi), ✕ olib tashlaydi. Yon paneldagi **✅ Odatlar** sahifasida har bir orzuning odatlari checklist bo'lib chiqadi: "Qildim / Qilmadim", oxirgi 7 kun, ketma-ket kunlar (🔥) va bajarilish foizi. Yangilashdan keyin: `python manage.py migrate` (0005_habits).
- **Rasmlar:** Render'ning bepul tarifida disk har deploydan keyin tozalanadi, shuning uchun diskdagi rasmlar "singan" bo'lib qolardi. Endi barcha rasmlar (avatar, orzu, xotira, albom) bazada saqlanadi (`dreams/storage.py`) va `/media/...` orqali beriladi. Katta rasmlar (>700 KB) saqlashda 1600 px gacha kichraytiriladi, limit 15 MB. Yangilashdan keyin: `python manage.py migrate` (0006_storedfile). Diskda qolgan eski rasmlar bo'lsa: `python manage.py import_media`. Eslatma: Render'da allaqachon yo'qolgan rasmlarni qayta yuklash kerak.
- **Rasm fonlari:** Sozlamalarda "Rasm fonlari" bo'limi bor (Dengiz, Tog'lar, Zich o'rmon, Shom, Koinot, Cho'l). Rasm tanlansa, butun sayt fonga qo'yiladi, kartalar, tugmalar va yozuvlar ranglari rasmga moslashadi va saqlanadi. Rasmlar: `dreams/static/img/bg/`. Yangilashdan keyin: `python manage.py migrate` (0007_photo_themes).
- **O'z rasmini fon qilish:** Sozlamalar → Rang → "📤 Rasm yuklash". Yuklangan rasm fonga qo'yiladi, sayt ranglari (tugmalar, kartalar, yon panel, yozuvlar) rasmning eng yorqin va o'rtacha ranglaridan hosil qilinadi (`dreams/palette.py`). Rasm bazada saqlanadi, "Mening rasmimni o'chirish" bilan olib tashlanadi. JPG/PNG/WEBP, 15 MB gacha. Yangilashdan keyin: `python manage.py migrate` (0008_custom_background).

## 📚 Til o'rganish bo'limi (`learn` ilovasi)
Yon paneldagi "Til o'rganish" guruhi: Bosh sahifa, Tillar, Ma'lumot qo'shish, So'zlarim, Test, Stickerlar, Statistika.
- **Tillar:** istalgancha til (bayroq bilan). Har bir tilning so'zlari, ma'lumotlari, testlari, stickerlari va statistikasi alohida. Yuqoridagi menyudan til almashtiriladi.
- **Ma'lumot qo'shish:** tayyor teglar (So'z yodlash, Grammatika, Qoidalar, Iboralar, Eslatmalar, Shaxsiy ma'lumot) + o'z tegingiz. "So'z yodlash" — "+ Yana kartochka" bilan ko'p kartochka; boshqa teglar — sarlavha + matn.
- **So'zlarim:** qidirish, saralash, yodlangan deb belgilash, tahrirlash, o'chirish.
- **Test:** variantli (4 variant, darhol yashil/qizil) va yozma (katta-kichik harf va ortiqcha bo'shliq farqsiz, "olma, olmaxon" kabi bir nechta javob). Natijalar server tomonida tekshiriladi va statistikaga yoziladi.
- **Stickerlar:** rangli yopishqoq qog'ozlar (7 rang, biroz egilgan). Muharrirda rang yoki o'z rasmingiz, matn, shrift, rang, o'lcham va joy (surib joylashtiriladi) — matn stickerning o'ziga yoziladi, jonli ko'rinadi. Rasmlar bazada saqlanadi.
- **Statistika:** tillar, yodlangan so'zlar, kartochkalar, stickerlar, testlar, to'g'ri javoblar, o'rganish vaqti + grafiklar.
- **Bildirishnomalar** (🔔), **parolni o'zgartirish** (Profil → 🔑).
- Yangilashdan keyin: `python manage.py migrate` (learn.0001). Sinash: `python manage.py test learn`.

## 📱 Moslashuvchan dizayn
Telefon (320 px dan), planshet va katta ekranlar: menyu ☰ orqali ochiladi, formalar bir ustunga o'tadi, tugmalar barmoq uchun yirik, oynalar telefonda pastdan chiqadi, iPhone "notch" uchun xavfsiz hududlar hisobga olingan.

## 🔐 Ro'yxatdan o'tgan foydalanuvchi qayta kira olmasa (MUHIM)
1. **Ma'lumotlar bazasi doimiymi?** Render'ning bepul veb-xizmatida disk vaqtinchalik: SQLite fayli har restart, deploy va 15 daqiqa harakatsizlikdan keyingi "uxlash"da o'chib ketadi — foydalanuvchilar, orzular, rasmlar yo'qoladi. Tekshiring: Render → veb-xizmat → **Environment** → `DATABASE_URL` bo'lishi shart. Yo'q bo'lsa: **New → PostgreSQL** yarating, "Internal Database URL" ni nusxalab, veb-xizmatga `DATABASE_URL` nomi bilan qo'shing (yoki `render.yaml` Blueprint'dan foydalaning).
2. **Free PostgreSQL 30 kundan keyin tugaydi** (yana 14 kun muhlat, keyin o'chiriladi — render.com/docs/free). Doimiy saqlash uchun pullik rejaga o'ting yoki boshqa doimiy Postgres (masalan, Neon/Supabase) ulang. Zaxira: `python manage.py dumpdata --natural-foreign --exclude contenttypes --exclude auth.permission > backup.json`.
3. Kodda: login endi **katta-kichik harfga va chetdagi bo'sh joyga qaramaydi** (telefon klaviaturasi birinchi harfni katta qiladi). Ro'yxatdan o'tishda xatolar aniq ko'rsatiladi. Render'da SQLite ishlatilsa — build logida ogohlantirish, superuser uchun saytda qizil ogohlantirish chiqadi.

## 📱 Menyu telefon/planshetda bosilmasligi — tuzatildi
Soyali qoplama (`side-overlay`) yon panel ustida turgan edi: panel xira bo'lib, bosish panelga emas, qoplamaga tushardi. Endi qoplama panel ostida.

## 💡 Maslahat
Orzu qo'shish formasida **💡 Maslahat** tugmasi (Duolar yonida): 15 ta maslahat + chiroyli duo; bosilsa tavsifga qo'shiladi, "Hammasini qo'shish" ham bor. Alohida sahifa: `/maslahat/` (yon panelda ham). Matnlar: `dreams/advice.py`.

## 🤲 Duolar sahifasi (yangilandi)
- **12 kategoriya** (Sog‘ayish, Rizq, Ilm, Orzu, Qalb xotirjamligi, Iymon, Oila, Nikoh, Tavba, Himoya, Baxt, Oxirat) — har biri alohida kartochka; bosilsa shu kategoriyadagi duolar ochiladi. Yuqorida kategoriyalar bo‘yicha filter va qidiruv bor.
- **Duo kartochkasi:** nomi → arabcha matni → o‘zbekcha talaffuzi → ma’nosi → manbasi; 📋 nusxalash va 🤍 sevimlilarga qo‘shish tugmalari. **Sevimlilar** alohida sahifada (`/duolar/favorites/`).
- **＋ Duo qo‘shish:** nomi, **«Qaysi maqsad uchun?» (majburiy, alohida maydon)**, kategoriya, arabcha, talaffuz, ma’no, manba. Saqlansa duo tanlangan kategoriyada paydo bo‘ladi; o‘zingiz qo‘shgan duoni tahrirlash/o‘chirish mumkin. Duo sukut bo‘yicha **faqat o‘zingizga ko‘rinadi** (maqsad shaxsiy bo‘lishi mumkin); «Boshqalar ham ko‘rsin» belgilansa hammaga ochiladi.
- **Tayyor duolar:** 26 ta (Qur’on oyatlari va sahih hadislar; manba har birida ko‘rsatilgan). Ular `dreams/duas.py` da; `python manage.py seed_duas` bazani yangilaydi (build.sh buni o‘zi bajaradi).
- Yangilashdan keyin: `python manage.py migrate` (0009_dua_categories). Sinash: `python manage.py test dreams`.
- ⚠️ Arabcha matn, talaffuz va ma’nolarni nashrdan oldin ishonchli manba (mus’haf, «Hisnul Muslim») yoki ustoz bilan solishtirib chiqing.

## 🌼 Shukurlar
Yon panelda **🌼 Shukurlar** (O‘tmish ostida). Nimaga shukr qilganingizni yozib boring: **xohlagancha uzun matn**, **xohlagancha rasm** (bir necha marta tanlash mumkin, tanlanganlarni ko‘rib, keraksizini olib tashlash mumkin) va **aniq sana va soat** (yil-oy-kun, soat:daqiqa; "Hozirgi vaqt" tugmasi bor). Yozuvlar yil va oy bo‘yicha guruhlanadi, yil/oy bo‘yicha filter va qidiruv bor; tahrirlash (rasmni olib tashlash/qo‘shish, vaqtni o‘zgartirish) va o‘chirish mumkin. Shukurlar **faqat egasiga ko‘rinadi**. Rasmlar bazada saqlanadi. Yangilashdan keyin: `python manage.py migrate` (0010_gratitude). Sinash: `python manage.py test dreams`.

# DREAMS — to'liq ishlaydigan versiya

## Kompyuteringizda ishga tushirish
- **Windows:** `start.bat` ni ikki marta bosing
- **Mac/Linux:** `./start.sh`

Keyin brauzerda http://127.0.0.1:8000 ni oching. Admin uchun: `python manage.py createsuperuser`.

(Qo'lda: `pip install -r requirements.txt`, `python manage.py migrate`, `python manage.py seed_missions`, `python manage.py runserver`)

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

# MiniTube — Django YouTube Clone

Django MVT arxitekturasida yozilgan kichik video platforma: ro'yxatdan o'tish, kanallar,
video yuklash va ko'rish, ko'rishlar hisoblagichi, izohlar va AJAX like.

**Texnologiyalar:** Python 3.11+, Django 5.2, SQLite3, HTML5, CSS3, vanilla JavaScript.
Tashqi frontend kutubxonalari yo'q; Python tomonda faqat `Django` va `Pillow`
(muqova rasmlarini xavfsiz tekshirish uchun).

## Ishga tushirish

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # admin panel uchun
python manage.py runserver
```

Ochiladigan manzillar:

- http://127.0.0.1:8000/ — bosh sahifa
- http://127.0.0.1:8000/admin/ — admin panel

## Testlar

```bash
python manage.py test
```

60 ta test autentifikatsiya, kanallar, video yuklash (shu jumladan soxta fayllar),
ruxsatlar, ko'rishlar, like va izohlarni tekshiradi.

## Funksiyalar

| Bo'lim | Nima qiladi |
|---|---|
| **Authentication** | Sign up, login, logout (POST), shaxsiy akkaunt sahifasi. Login qilmagan foydalanuvchi video joylay olmaydi. |
| **Channels** | Har bir foydalanuvchi bitta kanal ochadi (`OneToOneField`). Nomi va tavsifi bor, tahrirlash mumkin. Kanal sahifasida egasining videolari chiqadi. |
| **Videos** | Faqat kanal egasi o'z kanaliga video joylaydi: title, description va video fayl majburiy, muqova rasmi ixtiyoriy. Fayllar `MEDIA_ROOT` ichida saqlanadi. Bosh sahifa, qidiruv, "Trendda", video sahifasi. Egasi videoni o'chira oladi va fayllar diskdan ham o'chiriladi. |
| **Views** | Login qilgan foydalanuvchi `user` bo'yicha, anonim foydalanuvchi session kaliti bo'yicha bir marta hisoblanadi. Takror ochishda ko'rish qo'shilmaydi. |
| **Comments** | Login qilgan foydalanuvchi izoh yozadi. Muallif va vaqt ko'rsatiladi, muallif o'z izohini o'chira oladi. |
| **Likes** | AJAX (`fetch`), sahifa yangilanmaydi. Like qo'yish va qaytarib olish mumkin, bitta foydalanuvchi bitta like beradi. Like soni ko'rsatiladi. |

## Loyiha tuzilmasi

```
config/      sozlamalar, asosiy URL'lar, Range qo'llab-quvvatlaydigan dev media view
accounts/    ro'yxatdan o'tish, login/logout, profil
channels/    Channel modeli, kanal yaratish/tahrirlash/ko'rish
videos/      Video, Like, VideoView modellari, yuklash, ko'rish, like, validatorlar
comments/    Comment modeli, izoh qo'shish/o'chirish
templates/   Django shablonlari (base, partials va har bir ilova uchun)
static/      css/style.css, js/main.js
media/       yuklangan videolar va muqovalar (avtomatik yaratiladi)
```

## Ma'lumotlar bazasi modellari

- **User**: Django'ning o'rnatilgan modeli.
- **Channel**: `owner` (User bilan 1:1), `name` (unikal), `description`, `created_at`.
- **Video**: `channel`, `title`, `description`, `video_file`, `thumbnail`, `views_count`, `created_at`.
- **Like**: `user`, `video`, `created_at`. `(user, video)` juftligi unikal.
- **VideoView**: `video`, `user` (bo'sh bo'lishi mumkin), `session_key`, `created_at`.
  Shartli unikal cheklovlar: `(video, user)` login qilganlar uchun, `(video, session_key)` anonimlar uchun.
- **Comment**: `video`, `author`, `text`, `created_at`.

## Xavfsizlik

- **Fayl yuklash.** Kengaytma (`mp4, m4v, mov, webm, ogv, ogg`), hajm (200 MB gacha) va
  faylning ichki imzosi (magic bytes) tekshiriladi, shuning uchun `.mp4` deb qayta nomlangan
  HTML yoki EXE fayl qabul qilinmaydi. Fayl nomlari tasodifiy UUID bilan almashtiriladi.
  Muqova rasmini Pillow tekshiradi (JPG/PNG/WebP, 5 MB gacha).
- **Ruxsatlar.** Video va izohni o'chirish so'rovida obyekt joriy foydalanuvchi bo'yicha
  qidiriladi, shuning uchun begona foydalanuvchi 404 oladi. O'zgartiruvchi amallar faqat
  POST orqali ishlaydi. Video joylashda kanal formadan emas, `request.user` dan olinadi.
- CSRF himoyasi barcha formalar va AJAX so'rovlarida ishlaydi (`X-CSRFToken`).
  Shablonlarda avtomatik escaping yoqilgan, shuning uchun XSS ishlamaydi.

## Render'ga deploy

- **Build Command:** `./build.sh` (kutubxonalar, `collectstatic`, `migrate`)
- **Start Command:** `gunicorn config.wsgi:application`

Render'ning bepul tarifida disk vaqtinchalik: har deploy va qayta ishga tushishda SQLite
baza va yuklangan videolar o'chadi. Ma'lumotlar saqlanishi uchun Persistent Disk yoki
PostgreSQL + fayl saqlash xizmati kerak.

## Production uchun eslatma

Muhit o'zgaruvchilari: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0` va `DJANGO_ALLOWED_HOSTS`.
`python manage.py collectstatic` ni ishga tushiring. Statik va media fayllarni Nginx kabi
web-server orqali bering: `config/media.py` dagi Range qo'llab-quvvatlovchi view faqat
`DEBUG` rejimida ulanadi.

<div dir="rtl">

# صف نوبت آزمایشگاه

نام‌ها در queue.txt و هر اسم در یک خط ذخیره می‌شود. شماره نوبت طول فعلی صف بعد از اضافه شدن است و شناسه همیشگی نیست. فاصله‌های ابتدا و انتهای اسم حذف می‌شوند. اسم خالی، اسم بیشتر از ۴۰ کاراکتر، مقدار غیررشته‌ای و خط جدید پذیرفته نمی‌شوند.

## تست‌های استاد

از داخل part2:

</div>

```bash
python -m pip install -r requirements-dev.txt
pytest
```

<div dir="rtl">

## مرحله تک‌نسخه‌ای

</div>

```bash
cp .env.example .env
docker compose -f compose.single.yaml up -d --build
```

<div dir="rtl">

فایل Postman همراه تمرین را import می‌کنیم. اگر APP_PORT تغییر کرده باشد، متغیر baseUrl مجموعه را تغییر می‌دهیم. برای بررسی ماندگاری، Ali و Sara را اضافه می‌کنیم، یک next می‌زنیم و queue.txt را قبل و بعد از ساخت مجدد app مقایسه می‌کنیم.

</div>

```bash
docker compose -f compose.single.yaml exec app cat /data/queue.txt
docker compose -f compose.single.yaml rm -sf app
docker compose -f compose.single.yaml up -d app
docker compose -f compose.single.yaml exec app cat /data/queue.txt
docker compose -f compose.single.yaml down
```

<div dir="rtl">

down بدون گزینه v داده volume را نگه می‌دارد. تست همزمانی را روی صف مخصوص آزمایش و خالی انجام می‌دهیم؛ --drain تمام افراد را از صف خارج می‌کند.

## مرحله سه‌نسخه‌ای

</div>

```bash
docker compose up -d --build --scale app=3
docker compose exec proxy nginx -s reload
docker compose ps
python tools/concurrent_join.py --url http://localhost:8000 --drain
python tools/concurrent_next.py --url http://localhost:8000
docker compose logs proxy
```

<div dir="rtl">

در Compose نهایی فقط proxy پورت میزبان دارد. nginx نام app را با DNS داخلی Docker به آدرس نسخه‌ها تبدیل می‌کند. در log مقدار upstream مشخص می‌کند هر درخواست به کدام نسخه رسیده است. اگر app دوباره ساخته یا تعداد نسخه‌ها عوض شود، nginx را reload می‌کنیم تا IPهای تازه را بخواند. تکرار خودکار درخواست روی upstream خاموش است.

برای آزمایش نسخه بدون قفل، ابتدا روی صف آزمایشی خالی:

</div>

```bash
docker compose down
docker compose -f compose.yaml -f compose.race.yaml up -d --build --scale app=3
python tools/concurrent_join.py --url http://localhost:8000 --drain
docker compose -f compose.yaml -f compose.race.yaml down
```

<div dir="rtl">

نسخه بدون قفل در experiments قرار دارد و برای دیده شدن مشکل بین خواندن و نوشتن ۱۰ میلی‌ثانیه تاخیر دارد. این کد در image اصلی کپی نمی‌شود و فقط در آزمایش به صورت bind mount وصل می‌شود. نسخه نهایی app قفل دارد و تاخیر آزمایشی ندارد. قبل از برگشت به تست نسخه نهایی، خالی بودن queue.txt را بررسی می‌کنیم؛ اگر لازم باشد فقط صف مخصوص آزمایش را خالی می‌کنیم.

قفل روی queue.lock در همان volume است. هر عملیات فایل قفل را مستقل باز می‌کند و تمام خواندن، تغییر، نوشتن و محاسبه نتیجه زیر قفل انجام می‌شود. فایل queue.lock در حین اجرا نباید حذف شود. فایل موقت در همان پوشه ساخته می‌شود و جایگزینی با os.replace انجام می‌شود. این روش برای یک میزبان لینوکسی و volume محلی است؛ راه‌حل فایل مشترک روی چند میزبان نیست.

## بررسی محلی بدون Docker

</div>

```bash
PYTHONPATH=. python tools/check_processes.py --unsafe
PYTHONPATH=. python tools/check_processes.py
```

<div dir="rtl">

این بررسی از سه پردازش محلی استفاده می‌کند و جای آزمایش سه کانتینر و proxy را نمی‌گیرد. با --unsafe خروجی ناموفق طبیعی است.

</div>

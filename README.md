<div dir="rtl">

# تمرین دوم مبانی رایانش ابری

محمدمهدی باصری، شماره دانشجویی 40231007

مخزن: https://github.com/mahdi-baseri/cc-hw2

در part1 برنامه چهارخطی و آزمایش image قرار دارد. در part2 سرویس صف، تنظیمات Compose، تست‌های استاد و صفحه استاتیک قرار گرفته است. برنامه صف فقط از کتابخانه استاندارد پایتون استفاده می‌کند.

## تست

</div>

```bash
cd part2
python -m pip install -r requirements-dev.txt
pytest
```

<div dir="rtl">

تست‌های tests همان فایل‌های استاد هستند و تغییر نکرده‌اند. برای اجرای مستقیم روی ویندوز از WSL2 استفاده می‌شود، چون fcntl در پایتون ویندوز موجود نیست. اجرای Docker Desktop با Linux containers هم مناسب است.

## اجرا

</div>

```bash
cd part2
cp .env.example .env
docker compose up -d --build --scale app=3
docker compose ps
curl http://localhost:8000/health
```

<div dir="rtl">

اطلاعات بیشتر در README پوشه part2 و راهنمای کنار گزارش است. Workflow اصلی شش job دارد. workflow سوم با نام Docker evidence فقط برای جمع‌آوری خروجی آزمایش‌ها روی runner موقت GitHub است و دستی اجرا می‌شود.

گزارش فعلی نتیجه تست‌های محلی را دارد. خروجی Docker، انتشار و اسکرین‌شات‌های خواسته‌شده باید پس از اجرای واقعی اضافه شوند. بخش‌های امتیازی دیتابیس و Prometheus در این نسخه پیاده نشده‌اند.

</div>

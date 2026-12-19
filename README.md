# اقامتگاه | مرجع مالک و توسعه‌دهنده

**استاندارد مصوب مالک** — تصمیم‌های DEC-001، DEC-002 و DEC-003 برای توسعه و نگهداری این مخزن لازم‌الاجرا هستند. [مصوبه مالک](docs/development%20agent%27s%20docs/records/DEC/APPROVAL-001.md) و [وضعیت جاری تصمیم‌ها](docs/development%20agent%27s%20docs/records/DEC/INDEX.md) بر برچسب اولیه در متن تاریخی تصمیم‌ها مقدم‌اند.


[راهنمای قابل جست‌وجو](docs/development%20agent%27s%20docs/index.html) را با مرورگر باز کنید. «نظافت» یا quote را جست‌وجو کنید. قسمت اول هر کارت نشان می‌دهد چه کسی طبق سند، کدام کار را در چه صفحه‌ای انجام می‌دهد. قسمت آخر نشان می‌دهد تغییر جدول چه جاهایی را درگیر می‌کند. کارت‌ها مجوز اجرایی یا گواه تکمیل محصول نیستند.

| سازمان | عرضه | اقامت | رزرو | پرونده | مالی | اختلال | اسکان جایگزین |
|---|---|---|---|---|---|---|---|
| [01](docs/development%20agent%27s%20docs/01.md) | [02](docs/development%20agent%27s%20docs/02.md) | [03](docs/development%20agent%27s%20docs/03.md) | [04](docs/development%20agent%27s%20docs/04.md) | [06](docs/development%20agent%27s%20docs/06.md) | [07](docs/development%20agent%27s%20docs/07.md) | [08](docs/development%20agent%27s%20docs/08.md) | [08A](docs/development%20agent%27s%20docs/08A.md) |

## مرجع توسعه
[استاندارد](docs/development%20agent%27s%20docs/standard.md) · [کیفیت](docs/development%20agent%27s%20docs/nfr.md) · [انتخاب‌ها](docs/development%20agent%27s%20docs/records/DEC-002.md) · [گزارش اجرا](docs/development%20agent%27s%20docs/records/RUN-002.md) · [اسکیل](.agents/skills/residence-care/SKILL.md)

از ایندکس‌های [تصمیم](docs/development%20agent%27s%20docs/records/DEC/INDEX.md)، [تغییر](docs/development%20agent%27s%20docs/records/CHG/INDEX.md)، [باگ](docs/development%20agent%27s%20docs/records/BUG/INDEX.md)، [اختلاف](docs/development%20agent%27s%20docs/records/GAP/INDEX.md) و [اجرا](docs/development%20agent%27s%20docs/records/RUN/INDEX.md) فقط رکورد مرتبط را باز کنید.

### آماده‌سازی
در ریشه پروژه از محیط مجزای Python 3.12 استفاده کنید. در ویندوز پس از ساخت، محیط را با .venv\Scripts\Activate.ps1 فعال کنید. در لینوکس از source .venv/bin/activate استفاده کنید.

```sh
python -m venv .venv
# Activate environment before installing
python -m pip install --only-binary=:all: -r tools/requirements.txt
python -m pip check
python tools/care.py check
python tools/care.py show 04
python tools/care.py impact quote
python -m unittest discover -s tools -v
python tools/care.py graph-check
python tools/care.py db
python tools/care.py mutation
```

دو دستور آخر به initdb و postgres از یک نسخه در PATH نیاز دارند. هر اجرا پایگاه موقت جدا می‌سازد. آزمون مرورگر محلی به Node و Playwright نیاز دارد. با BROWSER_PATH اختیاری برای Chromium، دستور node tools/dashboard.test.cjs را اجرا کنید. جزئیات محیط در RUN ثبت شود.

### منبع و تولید
[شناسه‌ها](docs/development%20agent%27s%20docs/registry/ids.json) کلید پایدار هر ردیف صفحه را به گام آن پیوند می‌دهند. هنگام تغییر شماره گام شناسه را حفظ کنید. سند فنی، [نگاشت](residence-model-v02/trace.md) و [SQL](residence-model-v02/schema.sql) با شناسه‌ها ترکیب می‌شوند. [مرجع](docs/development%20agent%27s%20docs/registry/features.json) و [طرح اعتبارسنجی](docs/development%20agent%27s%20docs/registry/features.schema.json) همراه HTML و کارت‌ها تولید می‌شوند. جدول‌ها در سطح فرایندند. فیلدهای خالی نشان نبود شاهد اتصال صفحه به کد، مجوز یا تست هستند. پیش از اضافه شدن مسیرهای اجرایی، استخراج‌گر، طرح و تست تطابق دوطرفه آن‌ها را اضافه کنید. [دفتر مصوبات](docs/اسناد%20انسانی%20تولید%20شده%20من/دفتر%20تصمیم‌های%20سامانه%20اقامتگاه.docx) مرجع تصمیم‌های مالک است.

برای گراف، graphify explain quote --graph docs/development agent's docs/graph.json را به کار ببرید. گراف ابزار جست‌وجو است. محرک دیتابیس، رویداد، مسیر رشته‌ای، تنظیمات و تست SQL ممکن است ناقص باشند. بخش fingerprint و code_sources در tools/care.py دامنه فایل‌ها را مشخص می‌کنند. با افزوده شدن زبان یا مسیر جدید آن را بازبینی کنید.

### ثبت و بازبینی

```sh
python tools/care.py record decision DEC-003 proposed "عنوان" "متن کامل شامل گزینه‌ها، دلیل انتخاب، هزینه و خطر، حداقل ۱۲۰ نویسه"
python tools/care.py refresh
python tools/care.py audit
python tools/care.py generate REV-003
python tools/care.py check
```

نمونه بالا الگوست. شماره و متن واقعی لازم‌اند. انواع دیگر issue برای BUG یا GAP، change برای CHG و evidence برای RUN هستند. وضعیت‌های معتبر در tools/standard.py آمده‌اند. برای اضافه‌کردن صرف یک رکورد بدون تغییر ورودی، دستور generate را با شناسه بازبینی فعلی از docs/development agent's docs/baseline.json اجرا کنید.

پس از تغییر کد، refresh گراف را بازسازی می‌کند. audit اختلاف و اثر انگشت جدید را چاپ می‌کند. ابتدا اختلاف، شواهد و ریسک را بررسی کنید. با الگوی [REV-002](docs/development%20agent%27s%20docs/reviews/REV-002.json) فایل JSON جدیدی بسازید. scope برای نگهداری maintenance و برای تغییر مؤثر مطابق قالب PR است. به RUN و رکورد معتبر همان کار ارجاع دهید. سپس generate و آزمون‌های نهایی را اجرا کنید. تولید مجدد خودکار هنگام شکست کنترل ممنوع است.

### درخواست ادغام
[قالب](.github/pull_request_template.md) را تکمیل کنید. در انتهای پیام commit مرتبط پس از یک خط خالی، Record: CHG-002 با شناسه واقعی درج کنید. کنترل PR ارتباط آن را با تاریخچه بررسی می‌کند. فایل‌های docs تولیدی و رکورد بازبینی باید همراه منابع باشند. تغییر کنترل قبلی را مستقل از کد محصول نگه دارید.

[گردش‌کار](.github/workflows/residence.yml) کنترل PR و اجرای دستی و گزارش ۱۴ روزه دارد. در اجرای دستی بررسی متن PR انجام نمی‌شود. فعال‌سازی واقعی حفاظت شاخه، بازبینی مستقل و الزام قبولی کنترل خارج از این فایل است. این بسته نه به سرور متصل می‌شود و نه خودکار منتشر می‌شود.

### قاعده بازبینی از REV-003
پوشه ابزارهای مستندات در مسیر زیر است. آن را در دستورهای پوسته در گیومه بگذارید.

`docs/development agent's docs`

در گزارش RUN تازه، یک سطر مستقل با قالب `Fingerprint: <digest>` از خروجی audit قرار دهید. وضعیت سطر سوم تنها وضعیت معتبر است. partial بازبینی ناقص را نشان می‌دهد و گواه موفقیت کامل نیست. فایل‌های قبلی رکوردها را ویرایش نکنید. برای اصلاح، رکورد تازه بنویسید. در PR برچسب maintenance محدود به کارهای مستنداتی و موارد بدون تغییر کد اجرایی است. برای بازآرایی کد اجرایی نیز تا وجود تشخیص مستقل، رکورد و بررسی لازم است. در CI آزمون مرورگر نیز تعریف شده است.


## اجرای زیرساخت IS

راهنمای زیر مربوط به بوتکمپ است. ماژول اقامتگاه هنوز ثبت نشده است. [مرزهای توسعه](docs/residence-is.md)

## Integrated Systems — پلتفرم بوتکمپ

Monorepo پلتفرم **میکروسرویس + میکروفرانت** برای آموزش و توسعهٔ محصولات روی یک بستر مشترک (SSO، IAM، Gateway، Shell، Base Entity، Flow).

## شروع

```bash
npm install
npm run sandbox:setup   # اختیاری — محیط Docker روی پورت 5433
npm run dev:stack
```

Shell: **http://localhost:5173**

## مستندات

**[docs/README.md](docs/README.md)** — فهرست کامل:

1. [معرفی و مفاهیم](docs/01-introduction.md)
2. [ساختار پوشه‌ها](docs/02-project-structure.md)
3. [معماری](docs/03-architecture.md)
4. [سرویس‌ها](docs/04-services.md)
5. [فرانت و Shell](docs/05-frontends.md)
6. [دیتابیس](docs/06-databases.md)
7. [راه‌اندازی از صفر](docs/07-getting-started.md)
8. [راهنمای توسعه](docs/08-development.md)
9. [احراز هویت و IAM](docs/09-authentication-and-iam.md)
10. [پکیج‌های مشترک](docs/10-packages.md)
11. [عیب‌یابی](docs/11-troubleshooting.md)
12. [راه‌اندازی sandbox](docs/12-sandbox-fresh-setup.md)

## پورت‌های مهم (Development)

| سرویس | پورت |
|--------|------|
| Shell | **5173** |
| Gateway | 4000 |
| SSO API | 3002 |
| IAM API | 3003 |
| mf-login | 5176 |
| mf-iam | 5177 |

جدول کامل: [docs/05-frontends.md](docs/05-frontends.md)

## ساختار خلاصه

```
apps/              gateway, shell
services/general/  sso, iam, base-entity, flow-*
frontends/general/ mf-sso, mf-iam, mf-base-entity, mf-workflow-studio, mf-flow-monitor
packages/          shared-ui, http-redis-cache, ...
databases/         اسکیمای PostgreSQL
docs/              مستندات
```

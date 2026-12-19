# توسعه اقامتگاه روی IS
نسخه مبنا کامیت d5070ed است. دستورهای کنترل از ریشه اجرا می‌شوند. [راه‌اندازی محیط](12-sandbox-fresh-setup.md) و [قواعد فرانت](../RULE.md) را کنار [مصوبات](development%20agent%27s%20docs/records/DEC/INDEX.md) بخوانید.

| موضوع | شاهد در بوتکمپ |
|---|---|
| اجرای سرویس‌ها و عضویت در workspace | package.json |
| مسیر API و هویت | apps/gateway/src/config/services.ts و apps/gateway/src/middleware/auth.ts |
| ورود به محصول | apps/shell/src/frontendUrls.ts و apps/shell/src/routes.tsx |
| نمونه محصول | services/assessment/03-internship و frontends/assessment/03-mf-internship |
| داده اولیه محلی | scripts/sandbox و databases/sandbox-fresh |

مسیرهای پیشنهادی services/assessment/04-residence و frontends/assessment/04-mf-residence هنوز ایجاد نشده‌اند. مدل residence-model-v02 مرجع طراحی است. آزمون SQL در محیط موقت اجرا می‌شود. از اجرای schema روی داده‌های پلتفرم خودداری کنید. نسخه v01 آرشیوی است.

فهرست tools/is-base.json اثر انگشت فایل‌های پایه را نگه می‌دارد. فایل جدید یا تغییرکرده وارد بررسی می‌شود و حذف فایل پایه هم اختلاف ایجاد می‌کند. این فهرست را با تغییر محصول بازنویسی نکنید. برای تغییر مشترک، اثر بر ورود، مجوز، کارورزی و بازگشت را جدا بررسی کنید. شواهد تاریخی مخزن قبلی را به نسخه جدید تعمیم ندهید.

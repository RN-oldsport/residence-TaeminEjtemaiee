> برای is-residence ابتدا [تطبیق نسخه بوتکمپ](../residence-is.md) را بخوانید. این سند مربوط به IS اصلی است. مسیرها و قابلیت‌ها را با نسخه جاری کنترل کنید.

# مبنای معماری Integrated Systems

**تاریخ ثبت:** 2026-12-12  
**نقش این سند:** مبنای ثابت برای چت‌های بعدی با ایجنت، وقتی قرار است محصول تازه‌ای روی همین ریپو ساخته شود.  
**این سند چه نیست:** مشخصات محصول «شبیه ایر‌بی‌ان‌بی برای تأمین اجتماعی». آن محصول هنوز دامنه، نقش، صفحه و جدول خودش را ندارد. این فایل فقط می‌گوید پلتفرم از قبل چه معماری، چارچوب و تصمیمی را قفل کرده است.

هر جا جمله از سند یا کد آمده، منبع همان‌جا نوشته شده. اگر سند پلتفرم و کد با هم فرق دارند، هر دو ثبت شده‌اند و برنده اعلام نشده، مگر جایی که کد مسیر واقعی اجراست.

## ۰. دستور به ایجنت‌های بعدی

1. قبل از ساخت محصول جدید این فایل را بخوان. ورود، دسترسی، درگاه، پنجره، اطلاعات سازمانی و موتور گردش‌کار را از نو نساز.
2. محصول جدید = یک سرویس بک‌اند جدا + یک میکروفرانت جدا، وصل‌شده به همین پلتفرم. دستور ساخت در بخش ۷ است و منبعش `docs/08-development.md` است.
3. جدول، نقش و رفتار دامنهٔ محصول را داخل دیتابیس‌های پلتفرم (`sso_runtime`، `base_entity_runtime`، `flow_orchestrator`) قاطی نکن. سرویس‌ها به دیتابیس یکدیگر کوئری مستقیم نمی‌زنند (`docs/03-architecture.md`).
4. نام پوشه، پورت و اسکیمای محصول جدید در این سند تعیین نشده. فقط قاعدهٔ «پورت یکتا + پیشوند `/api/v1/<نام>` + ثبت در Gateway و Shell و IAM» تعیین شده است.
5. اگر این سند با کد اختلاف دارد، کدِ در حال اجرا را ملاک رفتار بگیر و اختلاف را در همین فایل به‌روز کن؛ اختلاف‌های شناخته‌شده در بخش ۱۲ هستند.

## ۱. این سیستم چیست

Integrated Systems یک مونوریپو (چند پروژه در یک مخزن) برای بستر آموزشی و توسعه است: چند سرویس مستقل با دیتابیس جدا، یک پنجرهٔ فرانت (Shell) که چند اپ کوچک (میکروفرانت) را به کاربر نشان می‌دهد، و یک Gateway که همهٔ APIهای مرورگر از آن رد می‌شوند و SSO + IAM دسترسی را کنترل می‌کنند (`README.md`، `docs/01-introduction.md`، `docs/README.md`).

نام پکیج روت: `integrated-systems`. توضیح داخل `package.json`: «پلتفرم یکپارچه — بوتکمپ توسعه میکروسرویس و میکروفرانت».

**مونولیت نیست.** کارها بین چند برنامهٔ جدا تقسیم شده‌اند که جدا اجرا می‌شوند و از شبکه با هم حرف می‌زنند. **مونوریپو هست:** همهٔ این برنامه‌ها زیر یک `package.json` با npm workspaces هستند (`docs/01-introduction.md`). یک‌جا بودن فایل‌ها به معنی یک‌برنامه‌بودن نیست.

محصول‌هایی که همین حالا روی این بستر سوار شده‌اند و جزء «هستهٔ پلتفرم» نیستند:

| محصول | سرویس | فرانت | پیشوند API | پورت سرویس (پیش‌فرض کد) |
|--------|--------|--------|------------|-------------------------|
| کارورزی | `services/assessment/03-internship` (`internship-service`) | `frontends/assessment/03-mf-internship` | `/api/v1/internship` | 4012 |
| آگهی‌تو | `services/assessment/04-marketplace` (`marketplace-service`) | `frontends/assessment/04-mf-marketplace` | `/api/v1/marketplace` | 4014 |

منبع پورت و پیشوند: `apps/gateway/src/config/services.ts` و `package.json` روت. منوی Shell این دو را دارد (`apps/shell/src/routes.tsx`). جدول منو در `docs/05-frontends.md` هنوز این دو را ندارد؛ کد جلوتر از آن سند است (بخش ۱۲).

## ۲. معماری که از قبل مشخص است

### ۲.۱ تکه‌های ثابت

| تکه | جا | نقش | پورت dev |
|-----|-----|------|----------|
| Shell | `apps/shell` | تنها نقطهٔ ورود کاربر. داشبورد کارت‌ها و redirect به میکروفرانت‌ها. در dev درخواست `/api` را به Gateway پروکسی می‌کند | 5173 |
| Gateway | `apps/gateway` | تنها درگاه API مرورگر. کوکی سشن را می‌خواند، احراز هویت و قانون IAM را چک می‌کند، بعد درخواست را به سرویس مقصد پروکسی می‌کند | 4000 |
| SSO | `services/general/00-sso` | ورود، سشن، ورود خارجی اگر پیکربندی شده باشد، جانشینی کاربر برای تست | 3002 |
| IAM | `services/general/00-iam` | نقش، قانون دسترسی، ثبت APIهای Gateway، بخش‌های مجاز فرانت | 3003 |
| Base Entity | `services/general/02-base-entity` | شخص، درخت سازمان، پروفایل نقش کاربر روی سازمان (UPRO)، lookup داخلی | 4001 |
| Flow Admin | `services/general/03-1-flow-admin` | استودیو: تعریف گراف فلو، فرم، دامنه، workspace، انتشار spec به runtime | 4022 |
| Flow Runtime | `services/general/03-2-flow-runtime` | اجرای instance: start، submit فرم، transition، scoring | 4021 |
| Flow Monitor | `services/general/04-flow-monitor` | پایش job و instance | 4023 |

منابع: `docs/01-introduction.md`، `docs/02-project-structure.md`، `docs/04-services.md`، `docs/05-frontends.md`.

شمارهٔ پوشه‌ها (`00-`، `02-`، `03-1-`) فقط مرتب‌سازی فایل‌سیستم است. نام npm کوتاه است: `sso`، `iam`، `base-entity`، `flow-admin`، `flow-runtime`، `flow-monitor` (`docs/02-project-structure.md`).

Gateway و Shell زیر `apps/` هستند، نه `services/`. در اجرا جزو همان stack بک‌اند/فرانت حساب می‌شوند (`docs/04-services.md`).

میکروفرانت‌های پلتفرم:

| فرانت | workspace | پورت dev | مسیر |
|--------|-----------|----------|------|
| mf-sso | `mf-sso` | 5176 | `/login/` |
| mf-iam | `mf-iam` | 5177 | `/iam/` |
| mf-base-entity | `mf-base-entity` | 5182 | `/base-entity/` |
| mf-workflow-studio | `mf-workflow-studio` | 3020 | `/workflow/` |
| mf-flow-monitor | `mf-flow-monitor` | 3023 | `/flow-monitor/` |

در dev، Shell به URL کامل پورت MF **redirect** می‌کند، نه iframe و نه یک bundle واحد (`docs/01-introduction.md`، `docs/05-frontends.md`). مسیر `/workflow/instances` و `/workflow/jobs` به flow-monitor می‌رود.

### ۲.۲ جریان درخواست (تصمیم ثابت)

مرورگر مستقیم به پورت 3002 یا 3003 یا سرویس محصول نمی‌زند. به Gateway روی `4000/api/v1/...` می‌زند (`docs/01-introduction.md`).

ورود:

1. کاربر `http://localhost:5173` را باز می‌کند.
2. ورود → redirect به `http://localhost:5176/login/`.
3. mf-sso فرم را نشان می‌دهد؛ `POST /api/v1/sso/...` از پروکسی به Gateway می‌رود.
4. SSO اعتبار را چک می‌کند، سشن را در Redis می‌نویسد، کوکی سشن ست می‌شود. نام کوکی در کد از `SESSION_COOKIE_NAME` می‌آید؛ سند معماری مثال `_lsr` را نوشته (`docs/03-architecture.md`).
5. برگشت به Shell یا MF دیگر. Gateway کوکی را می‌خواند و `req.session.user` را پر می‌کند.

درخواست محافظت‌شده:

```
مرورگر → GET /api/v1/... (+ Cookie)
      → Gateway
           → authMiddleware (سشن هست؟)
           → accessControlMiddleware (نقش / قانون IAM؟)
           → proxy به سرویس مقصد
      ← JSON
```

مسیرهای عمومی (login، health و مشابه) در whitelist `authMiddleware` از چک سشن معاف‌اند (`docs/03-architecture.md`). `GET /health` روی Gateway بدون auth است (`docs/04-services.md`).

Gateway به سرویس مقصد هدرهای کاربر را هم می‌فرستد، از جمله `X-User-Id`، نقش فعال، و workspace فلو (`docs/03-architecture.md`). تجربهٔ ثبت‌شدهٔ آگهی‌تو: آن سرویس دیگر به هدر `X-User-*` اعتماد نمی‌کند و هویت را از همان کوکی سشن / Redis می‌خواند (`services/assessment/04-marketplace/INTEGRATION.md`). این رفتار محصول آگهی است، نه بازنویسی سند پلتفرم. برای محصول جدید باید آگاهانه انتخاب شود کدام الگو، و در سند خودش ثبت شود.

### ۲.۳ Gateway درخواست را چطور پخش می‌کند

پیشوند ثابت API: `/api/v1` (`apps/gateway/src/config/services.ts`).

مقصدهایی که در کد آدرس جدا دارند:

| پیشوند | تابع / env | پیش‌فرض |
|--------|------------|---------|
| `/api/v1/sso` | `SSO_URL` | `http://localhost:3002` |
| `/api/v1/iam` | `IAM_URL` | `http://localhost:3003` |
| `/api/v1/base-entity` | `BASE_ENTITY_URL` | `http://localhost:4001` |
| `/api/v1/flow-admin` | `FLOW_ADMIN_URL` | `http://localhost:4022` |
| `/api/v1/flow-runtime` | `FLOW_RUNTIME_URL` | `http://localhost:4021` |
| `/api/v1/flow-monitor` | `FLOW_MONITOR_URL` | `http://localhost:4023` |
| `/api/v1/flow-orchestrator` | `FLOW_ORCHESTRATOR_URL` | `http://localhost:4020` |
| `/api/v1/internship` | `INTERNSHIP_URL` | `http://localhost:4012` |
| `/api/v1/marketplace` | `MARKETPLACE_URL` | `http://localhost:4014` |

هر پیشوند دیگری در `getTargetForPath` به `getServicesBaseUrl()` می‌افتد: env `SERVICES_BASE_URL` یا پیش‌فرض `http://localhost:3000`.

`apiPathPrefixes` علاوه بر ردیف‌های بالا این نام‌ها را هم فهرست کرده، بدون سرویس و پورت اختصاصی در همین فایل: `workflow`، `matrix`، `education`، `classes`، `in-class`، `exams`، `beyond-curriculum`، `health`، `sports`، `safety`، `maintenance`، `accounting`، `reporting`، `equity`، `school-hr`، `teacher-development`، `early-childhood`، `school-governance`، `namad`. بودنِ اسم در این آرایه به معنی وجود آن محصول نیست. کامنت بالای فایل هنوز می‌گوید همهٔ `/api/v1/*` به یک آدرس پایه می‌روند و «بعداً» به ازای هر پیشوند جدا می‌شود؛ تابع `getTargetForPath` برای ردیف‌های جدول بالا همان جداسازی را انجام داده است (بخش ۱۲).

فایل‌های کلیدی Gateway (`docs/03-architecture.md`):

| مسیر | نقش |
|------|-----|
| `src/index.ts` | bootstrap و زنجیرهٔ middleware |
| `src/config/services.ts` | URL سرویس‌ها و انتخاب مقصد |
| `src/config/session.ts` | سشن Redis |
| `src/middleware/auth.ts` | احراز هویت و whitelist |
| `src/middleware/accessControl.ts` | قوانین دسترسی |
| `src/routes/proxy.ts` | forward به upstream |

فایل‌های کلیدی Shell:

| مسیر | نقش |
|------|-----|
| `src/App.tsx` | routing و redirect به MF |
| `src/routes.tsx` | منو |
| `src/frontendUrls.ts` | URL کامل MF در dev |
| `vite.config.ts` | پورت 5173 و proxy `/api` |

### ۲.۴ حرف زدن سرویس با سرویس

- SSO برای فیلتر نقش بر اساس UPRO/سازمان به Base Entity با HTTP می‌زند (`BASE_ENTITY_URL`)، نه SQL مستقیم به دیتابیس Base Entity (`docs/04-services.md`).
- Flow Runtime برای دادهٔ فرم و موجودیت به Base Entity وابسته است (`docs/04-services.md`).
- API داخلی Base Entity: `/api/v1/base-entity/internal/...` با هدر `X-Internal-Secret` (`docs/04-services.md`).
- کلاینت آماده: `@integrated-systems/base-entity-client` (`docs/10-packages.md`).
- سرویس‌ها مستقیم به DB یکدیگر وصل نمی‌شوند. استثنای طراحی‌شده: SSO و IAM هر دو `sso_runtime` دارند (`docs/03-architecture.md`، `docs/06-databases.md`).
- سه سرویس فلو هر سه به یک دیتابیس `flow_orchestrator` وصل‌اند (`docs/01-introduction.md`).
- استودیو فلو یک workspace (UUID) انتخاب می‌کند. مقدار در سشن Gateway با کلید `flowWorkspaceId` ذخیره می‌شود تا درخواست‌های flow-runtime بدون هدر `X-Workspace-Id` هم به همان workspace محدود باشند (`docs/03-architecture.md`).

اگر محصول جدید بعد از یک گام فلو باید صدازده شود، الگوی موجود در آگهی این است که Flow Runtime با `FLOW_RUNTIME_SEND_BASE_URL` به پایهٔ URL همان محصول callback بزند (`services/assessment/04-marketplace/INTEGRATION.md`). این تنظیم مال flow-runtime است، نه اختراع موتور فلو داخل محصول.

### ۲.۵ توسعه در برابر اجرا

| موضوع | Development | Production (آن‌طور که سند نوشته) |
|--------|-------------|-----------------------------------|
| Shell / MF | پورت جدا | nginx با path (مثلاً `/iam/`، `/workflow/`) |
| API | `localhost:4000` | همان دامنه با `/api/v1` |
| کوکی secure | معمولاً false | true روی HTTPS |
| base میکروفرانت workflow | `/workflow/` | مثلاً `/_workflow/` |

منبع: `docs/03-architecture.md`.

بعضی MFها (مثل workflow-studio) پلاگین Module Federation دارند. در dev فعلی روش غالب redirect کامل به origin همان MF است، نه embed. embed تولیدی با path روی nginx توصیف شده (`docs/05-frontends.md`).

## ۳. چارچوب و ابزار (آنچه ریپو واقعاً استفاده می‌کند)

سند پلتفرم این‌ها را به عنوان استاندارد نوشته یا از ساختار پوشه برمی‌آید:

| لایه | انتخاب ثبت‌شده | منبع |
|------|----------------|------|
| زبان سرویس‌ها | TypeScript. نقطهٔ ورود معمول `src/index.ts`. build با `tsc` به `dist/` | `docs/08-development.md` |
| زمان dev سرویس | `tsx watch` | `docs/08-development.md` |
| HTTP سرویس | Node.js و Express (سند می‌گوید «یا مشابه») | `docs/01-introduction.md` |
| فرانت | React + Vite. build فرانت: Vite و `tsc` | `docs/02-project-structure.md`، `docs/08-development.md` |
| HMR فرانت | Vite | `docs/08-development.md` |
| UI مشترک پلتفرم | `@integrated-systems/shared-ui` (React). peer: MUI 6، Emotion، React 18 | `docs/10-packages.md` |
| UI استودیو فلو | جداست: `@medu/shared-ui` از `packages/shared-ui-ii` | `docs/05-frontends.md`، `docs/10-packages.md` |
| دیتابیس | PostgreSQL. سند راه‌اندازی نسخهٔ 16 را روی پورت 5432 می‌خواهد | `docs/06-databases.md`، `docs/07-getting-started.md` |
| سشن | Redis، نه جدول PostgreSQL | `docs/06-databases.md` |
| migration | Sequelize داخل سرویس، اگر آن سرویس migration داشته باشد. dump اسکیما در `databases/` فقط برای بالا آوردن محیط لوکال است، migration زنده نیست | `docs/02-project-structure.md`، `docs/06-databases.md` |
| Node | `>=18` در `engines` و `docs/07-getting-started.md` | `package.json` |
| workspaces | npm workspaces. دستور سند: `npm run dev -w <name>` | `docs/01-introduction.md` |
| اجرای همزمان | `concurrently` در اسکریپت‌های روت (`dev:stack`، `dev:services`، `dev:frontends`) | `package.json` |
| اعتبارسنجی | سند می‌گوید فعلاً عمدتاً build (`tsc` / vite) است، نه یک سوئیت تست سراسری | `docs/08-development.md` |
| محیط لوکال جدا | Docker sandbox: PostgreSQL پیش‌فرض 5433، Redis پیش‌فرض 6380 | `docs/12-sandbox-fresh-setup.md` |

نسخه‌هایی که در `package.json` شِل دیده می‌شود (نمونهٔ واقعی فرانت پلتفرم، نه قانون جداگانه): React `^18.3.1`، React Router `^6.28.0`، Vite `^5.4.10`، TypeScript `~5.6.0`، MUI `^6.1.6`، Emotion `^11.13`. سرویس SSO: Express `^4.21`، Sequelize `^6.37`، `express-session`، `connect-redis`، `ioredis`، `pg`.

**لایه‌بندی داخلی سرویس یک قانون سراسری نیست.** Base Entity الگوی `model → action → controller → route` با Sequelize و اسکیمای `entity` و `underscored: true` را برای خودش سند کرده (`services/general/02-base-entity/docs/STRUCTURE.md`). پاسخ کنترلر آنجا `{ ok, data, pagination }` است. آگهی‌تو در وابستگی‌هایش Sequelize ندارد و با `pg` کار می‌کند (`services/assessment/04-marketplace/package.json`). پس «همهٔ سرویس‌ها Sequelize و همان چهار لایه را دارند» تصمیم پلتفرم نیست.

فیلد `packageManager` در `package.json` روت مقدار pnpm دارد، در حالی که سندها و اسکریپت‌ها npm هستند (بخش ۱۲). تا وقتی تیم خلافش را ننوشته، روش نوشته‌شده در سند همان `npm install` و `npm run ... -w` است (`docs/07-getting-started.md`).

## ۴. تصمیم‌های داده

سه دیتابیس پلتفرم (`docs/06-databases.md`):

| دیتابیس | چه کسی |
|---------|--------|
| `sso_runtime` | SSO و IAM با هم. جدول‌های IAM از اول کنار SSO طراحی شده‌اند |
| `base_entity_runtime` | فقط Base Entity |
| `flow_orchestrator` | Flow Admin، Flow Runtime، Flow Monitor |

فایل‌های اسکیمای اولیه در `databases/`: `00-create-databases.sql`، `sso_runtime-schema.sql`، `base_entity_runtime-schema.sql`، `flow_orchestrator-schema.sql`. با `pg_dump --schema-only` گرفته شده‌اند. بعد از migration سرویس، به‌روزرسانی این dumpها اختیاریِ تیمی است (`docs/04-services.md`، `docs/06-databases.md`).

سشن:

| موضوع | تصمیم |
|--------|--------|
| محل | Redis با `SESSION_REDIS_URL` |
| رمز امضا | `SESSION_SECRET` باید بین Gateway و SSO یکی باشد. اگر فرق کند، login می‌شود و API بعدی 401 می‌دهد |
| کوکی | httpOnly، sameSite=lax |
| کد | `apps/gateway/src/config/session.ts` |

منبع: `docs/09-authentication-and-iam.md`. بدون Redis، login ممکن است لحظه‌ای کار کند ولی سشن پایدار نمی‌ماند (`docs/06-databases.md`).

Gateway برای کش قوانین دسترسی می‌تواند `GATEWAY_DATABASE_URL` داشته باشد (`docs/04-services.md`، `docs/09-authentication-and-iam.md`).

محصول جدید دیتابیس یا اسکیمای خودش را در سرویس خودش نگه می‌دارد (migration در همان سرویس؛ dump در `databases/` فقط اگر لازم باشد) (`docs/08-development.md`). نمونهٔ اجراشده: جدول‌های آگهی در اسکیمای `marketplace.*` هستند و موقع بالا آمدن همان سرویس ساخته می‌شوند، نه با ALTER روی دیتابیس پلتفرم (`services/assessment/04-marketplace/INTEGRATION.md`).

Seed آمادهٔ dev: `npm run sandbox:setup` سپس `npm run dev:stack` (`docs/12-sandbox-fresh-setup.md`). کاربر دموی سند: موبایل `09120000001`، رمز `sandbox-dev` مگر `SANDBOX_DEMO_PASSWORD` عوض شده باشد. این کاربر چند نقش دارد و نقش فعال از داخل اپ عوض می‌شود. مسیر سازمانی دمو در همان سند است (`IR2O2` تا مدرسه). محصول جدید اگر persona می‌خواهد، باید seed متعلق به خودش را داشته باشد؛ سند sandbox عمدتاً کارورزی و نقش‌های سازمانی آموزشی را توصیف می‌کند.

## ۵. تصمیم‌های احراز هویت و دسترسی

مدل (`docs/09-authentication-and-iam.md`):

1. کاربر در mf-sso لاگین می‌کند.
2. SSO سشن را در Redis می‌نویسد.
3. مرورگر کوکی را به Gateway می‌فرستد.
4. Gateway کاربر را می‌شناسد و قانون IAM را اعمال می‌کند.
5. درخواست به سرویس مقصد forward می‌شود.

نقش یک رشته است:

```
apps.<scope>.roles.<role-name>@<organ-path>
```

`@` مسیر سازمان را جدا می‌کند. SSO فهرست نقش‌ها را در سشن نگه می‌دارد. هر اپ می‌تواند نقش فعال خودش را داشته باشد: `activeRoleByApp` در سشن.

IAM این‌ها را نگه می‌دارد: Rules، path pattern برای URLهای API، Gateway APIs (endpointهای ثبت‌شده)، Frontend access sections (کدام نقش به کدام مسیر/کامپوننت UI حق دارد)، فرادادهٔ اپ و نام نقش. ذخیره در `sso_runtime`.

بخش فرانت: هر MF می‌تواند در `app.spec.ts` کامپوننت را با `componentAccess` علامت بزند. IAM بخش‌ها را با `frontend_slug`، `section_key`، `allowed_roles` نگه می‌دارد. ایمپورت با JSON به شکل `{ "frontends": [ ... ] }` و `POST /api/v1/iam/frontend-spec/import`. بعد از ایمپورت، نقش مجاز هر بخش در mf-iam تنظیم می‌شود.

قرارداد UI در `RULE.md` (جزئیات را به سندی ارجاع می‌دهد که در ریپو پیدا نشد: `docs/ai-guidelines/frontend-shared-ui-and-iam-component-access.md`):

1. دکمه، دیالوگ، جدول، صفحه‌بندی، فیلد متنی و اکشن از `@integrated-systems/shared-ui`؛ variant دکمه: `primary` / `secondary` / `danger`.
2. روی کنترل حساس `componentAccess={{ routePath, componentName }}`.
3. مسیر و نام فنی در یک فایل مرکزی (مثال سند: `iamPageComponents.ts`).
4. بخش بزرگ با `RequireComponentAccess` از همان پکیج.
5. MUI فقط جایی که shared-ui کافی نیست (مثال: Autocomplete، Tabs).

صفحات mf-iam که محصول جدید به آن‌ها وصل می‌شود: `/roles`، `/rules`، `/gateway-apis`، `/frontend-spec`، `/frontend-spec/:slug`، `/users`.

جانشینی (impersonation): SSO می‌تواند برای تست، سشن را موقتاً به کاربر دیگر ببرد. Gateway با `impersonationExpiryMiddleware` انقضا را چک می‌کند. سند می‌گوید فقط dev/test؛ در production سیاست سخت‌گیرانه (`docs/09-authentication-and-iam.md`).

رمزها و `SESSION_SECRET` فقط در `.env`. `.env` commit نمی‌شود (`docs/08-development.md`، `docs/09-authentication-and-iam.md`).

## ۶. گردش‌کار، اطلاعات پایه، فایل و UI مشترک — چه را خودِ محصول نسازد

**گردش‌کار چندمرحله‌ای** (ثبت → بررسی → تأیید/رد → برگشت) مال Flow است، نه یک موتور وضعیت که محصول از صفر بنویسد:

- تعریف و فرم و انتشار: Flow Admin + میکروفرانت workflow-studio.
- اجرای پرونده: Flow Runtime. امتیاز فرم با `@integrated-systems/form-scoring-core`.
- دیدن گیر کردن کار: Flow Monitor.

**شخص و درخت سازمان** مال Base Entity است: persons، organ (در سند مثال استان/منطقه/مدرسه آمده)، پروفایل نقش روی سازمان. اگر محصول به «این کاربر در کدام واحد سازمانی است» نیاز دارد، lookup از Base Entity است (HTTP یا `base-entity-client`)، نه جدول شخص موازی و نه SELECT به `base_entity_runtime`.

**فایل** در پلتفرم کلاینت `@integrated-systems/file-server-client` را دارد و shared-ui به آن وابسته است (`docs/10-packages.md`). سند جزئیات سرور فایل را به عنوان یک سرویس مستقل در جدول سرویس‌های `docs/04` نیاورده است.

**کش HTTP** در Gateway: `@integrated-systems/http-redis-cache`.

**پکیج‌های مشترک فعلی** (`docs/10-packages.md` و workspaces روت):

| پوشه | نام npm | مصرف ثبت‌شده |
|------|---------|----------------|
| `packages/http-redis-cache` | `@integrated-systems/http-redis-cache` | Gateway |
| `packages/base-entity-client` | `@integrated-systems/base-entity-client` | SSO، Flow، کمک‌های Gateway |
| `packages/form-scoring-core` | `@integrated-systems/form-scoring-core` | Flow Runtime و Studio |
| `packages/file-server-client` | `@integrated-systems/file-server-client` | shared-ui |
| `packages/shared-ui` | `@integrated-systems/shared-ui` | mf-sso، mf-iam، mf-base-entity؛ آگهی هم به آن وابسته است |
| `packages/shared-ui-ii` | `@medu/shared-ui` | فقط استودیو workflow |
| `packages/vocational-school-access` | در `docs/10` نیامده | `dev:services` قبل از بالا آمدن سرویس‌ها آن را build می‌کند |

وابستگی داخل مونوریپو با پروتکل `file:` است، مثلاً `"@integrated-systems/shared-ui": "file:../../../packages/shared-ui"`. در dev، MFها اغلب alias مستقیم به `packages/shared-ui/src` دارند و لازم نیست اول shared-ui را build کنند. `base-entity-client` قبل از `dev:services` build می‌شود و خودِ آن اسکریپت این build را انجام می‌دهد.

پکیج تازه فقط با این چهار قدم (`docs/10-packages.md`): پوشه در `packages/`، `"name": "@integrated-systems/..." `، اضافه به `workspaces` روت، وابستگی `file:` در مصرف‌کننده، سپس `npm install`.

## ۷. دستور ثابتِ اضافه کردن محصول (همین را برای محصول جدید اجرا کن)

منبع: بخش «افزودن محصول جدید» در `docs/08-development.md`. اسم `my-product` در سند فقط جا نگه داشته است.

1. **سرویس** در `services/<domain>/<name>/` با `package.json` (نام workspace)، `src/index.ts`، `.env.example`.
2. **میکروفرانت** در `frontends/<domain>/mf-<name>/`. Vite با پورت یکتا و `base` برابر مسیر عمومی (مثل `/my-product/`). `base` باید با مسیری که Shell می‌شناسد یکی باشد تا asset درست لود شود (`docs/05-frontends.md`).
3. **ثبت workspace** در `package.json` روت (آرایهٔ `workspaces` و در صورت نیاز اسکریپت `dev:...`). بعد از اضافه یا حذف workspace: `npm install --package-lock-only --ignore-scripts` (`docs/08-development.md`).
4. **Gateway:** در `apps/gateway/src/config/services.ts` پیشوند را به `apiPathPrefixes` اضافه کن، تابع URL از env، و شاخه در `getTargetForPath`. در `apps/gateway/.env.example` متغیر `MY_PRODUCT_URL=http://localhost:4xxx`.
5. **Shell:** آیتم منو در `apps/shell/src/routes.tsx` و URL در `apps/shell/src/frontendUrls.ts`. override اختیاری با envهای `VITE_*_URL`.
6. **IAM:** ثبت API در gateway-apis، قانون path pattern، بخش‌های فرانت (JSON import در mf-iam).
7. **دیتابیس:** migration یا ساخت اسکیما داخل خود سرویس. DB پلتفرم را برای جدول محصول عوض نکن.

فرانت محصول در dev باید `/api` را به Gateway پروکسی کند و کوکی را بفرستد:

```ts
proxy: { '/api': { target: 'http://localhost:4000', changeOrigin: true } }
```

`credentials: 'include'` (`docs/05-frontends.md`). بدون Gateway و SSO، APIها 401 می‌دهند.

دامنهٔ پوشه در ریپو امروز دو مقدار واقعی دارد: `general` برای هسته، `assessment` برای کارورزی و آگهی. سند دامنهٔ سومی را ممنوع نکرده؛ `<domain>` را محصول انتخاب می‌کند و باید در هر دو مسیر سرویس و فرانت یکی باشد.

چرخهٔ روزمرهٔ یک سرویس (`docs/04-services.md`): `npm run dev -w <workspace>`، تغییر در `src/`، قبل از commit برای workspaceهای عوض‌شده `npm run build`. بالا آوردن همه: `npm run dev:stack` (سرویس‌ها، و فرانت‌ها بعد از سالم شدن `http://127.0.0.1:4000/health`).

## ۸. قرارداد فرانت که سند برای MF نوشته

ساختار معمول (`docs/05-frontends.md`):

```
src/App.tsx       routing داخلی
src/pages/        صفحات
src/api/client.ts fetch به /api/v1/<سرویس>
src/app.spec.ts   منو و دسترسی کامپوننت
vite.config.ts    port + base + proxy /api
package.json
.env.example
```

Shell مسیر `/` را داشبورد کارت‌ها می‌کند (`FrontendThumbs`). بقیهٔ مسیرهای MFدار redirect هستند.

کامپوننت‌های اسم‌برده در shared-ui: `Button`، `DataGrid`، `Modal`، `AuthGuard`، `PageTabsRoutes`، `ThemeProvider` (`docs/10-packages.md`). استودیو فلو از این مجموعه استفاده نمی‌کند.

آگهی‌تو علاوه بر shared-ui از Tailwind 4 هم استفاده می‌کند (`frontends/assessment/04-mf-marketplace/package.json`). سند پلتفرم Tailwind را استاندارد MFها اعلام نکرده. برای MF پلتفرمی (sso، iam، base-entity) استاندارد نوشته‌شده shared-ui + MUI است.

## ۹. محیط، راز، و چیزهایی که commit نمی‌شوند

- `.env` از `.env.example` کپی می‌شود و در git نیست (`docs/02-project-structure.md`).
- `.gitignore` شامل `.env`، `node_modules`، `dist` است.
- `raya-cli.json` در روت «متادیتای deploy داخلی (اختیاری)» توصیف شده (`docs/02-project-structure.md`). جزئیات deploy تولیدی بیشتر از جدول nginx در بخش ۲.۵ در سند معماری نیامده.
- Redis و PostgreSQL در dev به اینترنت عمومی وصل نشوند (`docs/09-authentication-and-iam.md`).
- IDE: سند می‌گوید `.vscode` commit‌شده نیست (`docs/08-development.md`).

Sandbox (`docs/12-sandbox-fresh-setup.md`): Docker، Node 18+، `psql` در PATH، پورت‌های 5433 و 6380 آزاد. `npm run sandbox:setup` یعنی compose بالا، ساخت DB و load اسکیما، seed، نوشتن `.env` سرویس‌ها. `sandbox:reset` volume را پاک می‌کند و از نو می‌سازد. پورت‌ها با `scripts/sandbox/config.local.env` قابل تغییرند (`SANDBOX_PG_PORT`، `SANDBOX_REDIS_PORT`، `SANDBOX_DEMO_PASSWORD`).

ورود با رمز فقط اگر `SSO_PASSWORD_LOGIN_ENABLED=true` در env سرویس SSO باشد (`docs/07-getting-started.md`، `docs/12-sandbox-fresh-setup.md`).

## ۱۰. آنچه این معماری عمداً به محصول جدید نمی‌دهد

این‌ها تصمیم محصول‌اند و تا وقتی سند محصول جدا نوشته نشود، ایجنت نباید از روی آگهی‌تو یا کارورزی کپی‌شان کند و اسمش را «معماری پلتفرم» بگذارد:

- موجودیت‌های کسب‌وکار (اقامتگاه، رزرو، میزبان، بیمه، پرداخت، تقویم).
- نقش‌های دامنه و اینکه کدام نقش چه صفحه‌ای می‌بیند. فقط *شکل* رشتهٔ نقش و *محل* ثبتش (IAM + Base Entity) مشخص است.
- اینکه گردش تأیید از Flow رد شود یا وضعیت ساده داخل خود سرویس باشد. پلتفرم Flow را برای گردش چندمرحله‌ای آماده کرده؛ اجبارِ «هر محصول حتماً فلو دارد» در سند افزودن محصول نیامده. آگهی انتشار آگهی را به Flow وصل کرده (`INTEGRATION.md`)؛ این انتخاب آن محصول است.
- ظاهر اختصاصی فراتر از shared-ui (رنگ برند، چیدمان شبیه یک سایت خاص).
- پورت دقیق، نام دامنهٔ پوشه، نام اسکیما، و پیشوند نهایی API. قاعده هست، مقدار نیست.
- اینکه محصول به هدر `X-User-*` اعتماد کند یا مثل آگهی سشن Redis را خودش بخواند.

## ۱۱. چک‌لیست کوتاه برای شروع محصول جدید

ایجنت محصول را تمام‌شده حساب نکند مگر این‌ها رخ داده باشد:

- [ ] سرویس و MF داخل مونوریپو و workspace روت
- [ ] پیشوند `/api/v1/<نام>` در Gateway به پورت خود سرویس
- [ ] منو و URL در Shell
- [ ] پروکسی `/api` فرانت به Gateway و ارسال کوکی
- [ ] ورود فقط از SSO؛ `SESSION_SECRET` و Redis با Gateway مشترک، اگر سرویس سشن را خودش می‌خواند
- [ ] API و بخش UI در IAM ثبت شده
- [ ] شخص/سازمان از Base Entity، نه جدول موازی
- [ ] جدول‌های محصول در ذخیرهٔ خود محصول
- [ ] اگر فرایند چندمرحله‌ای با Flow است: فلو در Flow Admin/Runtime و callback به URL خود محصول
- [ ] `.env.example` بدون راز واقعی
- [ ] `npm run build -w <workspace>` برای تکه‌های عوض‌شده

## ۱۲. اختلاف سند و کد که موقع کار باید دانسته شود

1. کامنت `apps/gateway/src/config/services.ts` می‌گوید همهٔ `/api/v1/*` به یک پایه می‌روند و مسیریابی جدا «بعداً» است. کد همان فایل برای sso، iam، base-entity، flow-*، internship و marketplace آدرس جدا برمی‌گرداند. پیشوندهای فهرست‌شدهٔ بدون تابع URL به `SERVICES_BASE_URL` (پیش‌فرض پورت 3000) می‌روند. سرویس واقعی روی 3000 در جدول `docs/04-services.md` نیست.
2. `docs/05-frontends.md` منوی Shell را بدون کارورزی و آگهی‌تو نوشته. `apps/shell/src/routes.tsx` هر دو را دارد (`/internship`، `/marketplace`) به‌اضافهٔ `/md-viewer`.
3. `package.json` روت `packageManager` را pnpm اعلام کرده. سند راه‌اندازی و اسکریپت‌ها npm هستند.
4. `docs/10-packages.md` پکیج `vocational-school-access` را در جدول پکیج‌های فعال نیاورده، ولی جزو workspaces است و `dev:services` آن را build می‌کند.
5. `RULE.md` به `docs/ai-guidelines/frontend-shared-ui-and-iam-component-access.md` و قانون `.cursor/rules/shared-ui-iam-access.mdc` ارجاع می‌دهد. آن فایل راهنما در `docs/ai-guidelines/` هنگام ثبت این سند وجود نداشت. متن قابل‌اتکا همان پنج بند `RULE.md` است.
6. `docs/02-project-structure.md` درخت را تا هستهٔ `general` نشان می‌دهد و محصول‌های `services/assessment` و `frontends/assessment` را در آن درخت خلاصه نکرده. وجودشان در workspaces روت و Gateway واقعی است.
7. آگهی به هدرهای کاربرِ Gateway اعتماد نمی‌کند (`INTEGRATION.md`). سند معماری هنوز forward با `X-User-Id` و نقش را رفتار Gateway می‌داند. هر دو درست‌اند در سطح خودشان: Gateway هدر را می‌فرستد؛ آگهی آن را منبع هویت حساب نمی‌کند.

## ۱۳. منابع این سند

| موضوع | فایل |
|--------|------|
| معرفی | `docs/01-introduction.md`، `docs/README.md`، `README.md` |
| درخت پوشه | `docs/02-project-structure.md` |
| جریان و Gateway | `docs/03-architecture.md`، `apps/gateway/src/config/services.ts` |
| سرویس‌ها | `docs/04-services.md` |
| فرانت و Shell | `docs/05-frontends.md`، `apps/shell/src/routes.tsx` |
| دیتابیس و Redis | `docs/06-databases.md` |
| نصب | `docs/07-getting-started.md` |
| افزودن محصول | `docs/08-development.md` |
| SSO و IAM | `docs/09-authentication-and-iam.md` |
| پکیج‌ها | `docs/10-packages.md` |
| sandbox | `docs/12-sandbox-fresh-setup.md` |
| قرارداد UI | `RULE.md` |
| لایهٔ Base Entity | `services/general/02-base-entity/docs/STRUCTURE.md` |
| نمونهٔ سوار کردن محصول | `services/assessment/04-marketplace/INTEGRATION.md` |
| workspaces و موتور اجرا | `package.json` روت |

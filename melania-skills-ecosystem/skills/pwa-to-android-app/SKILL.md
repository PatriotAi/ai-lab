---
name: pwa-to-android-app
description: "Ship a single-file HTML/JS app as an installable PWA, then path to a real Android APK. Covers inlining (manifest as data URI, base64 icons), why offline needs a same-origin sw.js (blob: rejected), content:// vs HTTPS (mic/WebGPU), Netlify Drop testing, one-button auto-update via version.json, cloud APK builds via GitHub Actions without a PC; honest limits first. ALWAYS use when packaging a web app for phone install, making a PWA, building an APK, enabling auto-updates, or the user says: зробити аплікацію, інсталювати на смартфон, PWA, APK, авто-оновлення однією кнопкою, мікрофон не працює, content:// не працює, зібрати APK на телефоні, single file, self-contained HTML, Netlify, GitHub Actions build. Also triggers for: add to home screen, service worker, installable app, Capacitor, cloud build, TWA/Bubblewrap, share target, «віджет — це вже аплікація?». DO NOT use for pure backend services, desktop-only apps, iOS-native development, or screen design / page performance with no install."
license: MIT
metadata:
  version: 1.5.0
  author: Melania (Master Administrator)
  category: packaging
  created: 2026-06-02
  last_updated: 2026-12-20
---

# PWA → Android App — v1.5.0
> Напрацьовано на AI Gateway. Шлях від single-file HTML до інсталюваної аплікації з авто-оновленнями, включно зі збіркою APK повністю з Android-телефону (без ПК).
> Українською-перша: пояснення й приклади — українською за замовчуванням; код та технічні ідентифікатори лишаються англійською. Перемикання мови лише слідом за користувачем.


## 🛡️ Протокол Збереження Перед Оновленням (ОБОВ'ЯЗКОВО)
Обов'язковий перед БУДЬ-ЯКОЮ зміною цього скіла. **Канонічне джерело (не дублювати тут):** `melania` — секції «🛡️ Протокол Збереження Перед Оновленням» + «Update Workflow» + «Core Rule 10 — Re-Read Before Update».

Стисло: re-read диску → порівняти версії (диск новіший → диск база) → integrity-diff → validation-mesh → safety-compliance-gate (перед пакуванням/публікацією) → backup/snapshot → merge-not-replace → bump+CHANGELOG → показати diff і чекати явного схвалення MA (Закон II).

---

## Core Rule
Мікрофон, WebGPU, камера працюють ТІЛЬКИ в secure context (HTTPS/localhost). `content://` та `file://` їх блокують — це обмеження браузера, не упаковки. Перший крок до робочого застосунку = HTTPS-хостинг (Netlify Drop), не Termux-сервер.

## Чесна межа перед обіцянками
- Спершу межі, потім обіцянки. Власна встановлювана PWA чи APK потребує **хостингу (HTTPS), домену**, а для
  приватних даних — **системи входу**; це окреме конкретне «так» власника, не побічний крок.
- **Нічого не публікувати й не завантажувати** на зовнішні сервіси (хостинги, магазини, хмарні збірки) і **не
  підключати акаунти власника** без його окремого підтвердження саме цієї дії. Netlify Drop, push у репо зі
  збіркою, Play Console — кроки, які робить власник або які виконуються після його «так».
- **Віджет / ярлик на головному екрані — місток до застосунку, а не самостійна аплікація**; так і називати.
  «Щоб віджет сам усе робив офлайн» = справжня PWA/APK (хостинг, домен, вхід) — з окремим «так».

---

## Critical Facts (часта плутанина)
- **[C] Проблема мікрофона ≠ упаковка.** Це secure-context. Netlify Drop (drag, миттєвий HTTPS, без акаунта) вирішує одразу.
- **[E] Service worker НЕ вбудовується в один файл.** (перевірено браузерним прогоном `tests/mobile-agent-browser.mjs`, Chromium, 2026-07-24) `blob:`/`data:`-URL для реєстрації SW браузер відхиляє → офлайн вимагає окремого same-origin `sw.js` (див. Pattern 1). Без нього застосунок усе одно ставиться й працює — просто без офлайн-кешу.
- **[C] Android Studio НЕ існує для Android.** Збірка APK на самому телефоні — тільки через Termux (важко) або **хмару (GitHub Actions, реально)**.
- **[C] PWABuilder** (TWA) — найлегший APK, але мікрофон тільки через Chrome, ламається на не-Google пристроях. **Capacitor** надійніше (нативний доступ), але потребує збірки.
- **[C] Код браузерного JS завжди видно** (View Source). Реальний захист логіки = серверна частина, не клієнт. Мініфікація ускладнює, але не приховує.
- **[C] Netlify free**: 100GB трафіку/міс; приватність через невгадуваний URL. **GitHub Pages free** = публічний репо (приватний тільки Pro).
- **[C] `content://` і `file://` — не secure context:** мікрофон, камера, WebGPU і **push** там не працюють; потрібен HTTPS або встановлений застосунок (оболонка).
- **[C] Маніфест як data URI й іконки base64** — для роздачі одним файлом; встановлюваність дає лише роздача з HTTPS-хостингу або оболонка (TWA/Capacitor), а офлайн — ще й окремий `sw.js`. Файл, відкритий із чату чи файлового менеджера, — документ, не встановлений застосунок.

---

## Pattern 1 — Self-contained single file (для роздачі)

Вбудувати все в один HTML щоб роздавати одним файлом: стилі, скрипти, іконки base64, дані — **жодних
зовнішніх запитів**, тоді файл працює з чату й офлайн як документ. Чесно позначати: це **знімок**; збереження й
живий стан — у встановленому застосунку.

```python
import base64, json
# manifest як data URI
mdu = "data:application/manifest+json;base64," + base64.b64encode(json.dumps(manifest).encode()).decode()
html = html.replace('<link rel="manifest" href="manifest.json"/>', f'<link rel="manifest" href="{mdu}"/>')
# icons як base64
html = html.replace('href="icon-192.png"', f'href="data:image/png;base64,{b64("icon-192.png")}"')
```

**⚠️ Межа «одного файлу»: service worker вбудувати НЕ можна.** Реєстрація SW із
`blob:`-URL (як і з `data:`) браузером **відхиляється**: `The URL protocol of the script
('blob:…') is not supported` (перевірено браузерним прогоном 2026-07-24, Chromium).
Скрипт SW має бути **same-origin файлом**. Отже «повністю один файл» і справжній офлайн —
несумісні: обирай свідомо.

```javascript
// Роздача теки (є офлайн): sw.js лежить поруч; один файл — просто без офлайн-кешу.
const secureOrigin = location.protocol==="https:" || ["localhost","127.0.0.1"].includes(location.hostname);
if("serviceWorker" in navigator && secureOrigin){
  const probe = await fetch("./sw.js",{method:"HEAD",cache:"no-store"});   // нема — не помилка
  if(probe.ok){
    await navigator.serviceWorker.register("./sw.js");
    await navigator.serviceWorker.ready;
    // Інакше сторінка потрапить у кеш лише з ДРУГОГО відкриття:
    // перше завантаження відбувається до того, як SW почав контролювати клієнта.
    (await caches.open(`app-${APP_VERSION}`)).add(location.href).catch(()=>{});
  }
}
```
> SW не повинен кешувати API-виклики (/v1/, api., localhost, esm.run) і `version.json`
> (інакше оновлення не буде видно) — тільки app shell.

## Pattern 2 — One-button auto-update (як професійні сервіси)

```javascript
const APP_VERSION="9.4.0";
const UpdateChecker={
  getUrl(){return localStorage.getItem("updateUrl")||"";}, // Netlify/GitHub version.json
  isNewer(a,b){const pa=a.split(".").map(Number),pb=b.split(".").map(Number);
    for(let i=0;i<3;i++){if((pa[i]||0)>(pb[i]||0))return true;if((pa[i]||0)<(pb[i]||0))return false;}return false;},
  async check(){const u=this.getUrl();if(!u)return{available:false};
    const d=await(await fetch(u+"?t="+Date.now(),{cache:"no-store"})).json();
    return{available:this.isNewer(d.version,APP_VERSION),latest:d.version,notes:d.notes};},
  async apply(){ // лише після згоди користувача: зберегти стан → очистити SW кеші → hard reload
    if(typeof saveState==="function") await saveState(); // незбережена робота (чернетки, форми) — у localStorage/IndexedDB ДО reload
    if("caches"in window){const k=await caches.keys();await Promise.all(k.map(x=>caches.delete(x)));}
    location.reload(true);},
};
// При старті: check() → банер "Доступне оновлення" → кнопка → apply()
```
`version.json`: `{"version":"9.5.0","notes":"що нового","url":"..."}`
> Робочий процес оновлення: змінив файл на Netlify + бампнув version.json → у всіх банер → одна кнопка.
> **Оновлення не губить даних:** перед `apply()` — збереження стану; `caches.delete` чистить лише кеш оболонки
> (localStorage/IndexedDB не чіпає) — тому дані користувача тримати там, а не в Cache Storage. Мовчазного
> оновлення без згоди немає.

### Мінімум встановлюваної PWA (потрібен HTTPS-хостинг)
- `manifest.webmanifest`: `name`, `short_name`, `display: standalone`, іконки **192 і 512 + maskable**,
  `theme_color`/`background_color` під світлу й темну теми.
- `sw.js`: кеш **оболонки** з версією в назві кешу; дані користувача без потреби не кешувати; **секрети в кеш —
  ніколи**.
- Share Target, Web Push, Background Sync — лише за реальної потреби й дозволу; push потребує сервера й згоди
  користувача (нижче — патерни).

## Pattern 3 — Шлях до APK (вибір за можливостями)

| Можливість користувача | Рекомендований шлях |
|------------------------|---------------------|
| Має ПК | Capacitor + Android Studio локально |
| Тільки телефон, є GitHub | **GitHub Actions хмарна збірка** (код у репо → Actions збирає APK → качаєш) |
| Тільки телефон, без хмари | Termux + JDK + Android SDK CLI + Gradle (важко, повільно, але локально) |
| Не готовий до APK | PWA "Додати на головний екран" (працює зараз) |

**GitHub Actions** = єдиний реальний шлях зібрати APK повністю з телефону: пишеш код у браузері → push у репо → workflow збирає → завантажуєш готовий .apk.

Варіанти за можливостями: **TWA** (обгортка PWA; потрібні домен і Digital Asset Links), **Capacitor** (нативні
плагіни, локальні файли), **хмарна збірка**, коли немає свого комп'ютера.
- **Підпис, ключі й акаунт магазину — власність власника.** Ключі не зберігати в репозиторіях і чатах (лише
  секрети CI / сховище власника); публікація в Play — окреме рішення з рев'ю вимог магазину
  (`references/play-store.md`).
- **Тест на реальному пристрої:** встановлення, оновлення поверх старої версії, офлайн, дозволи, темна тема,
  розміри екранів.

---

## Behavior

| Ситуація | ✓ Дія | ✗ Ніколи |
|----------|-------|----------|
| Мікрофон не працює на content:// | пояснити secure-context, направити на Netlify Drop | радити Termux-сервер як перше рішення |
| Користувач хоче APK на телефоні | GitHub Actions хмарна збірка | обіцяти Android Studio на телефоні |
| Роздати одним файлом | inline manifest+icons; сказати, що офлайну не буде без `sw.js` | обіцяти офлайн з вбудованим blob-SW |
| Потрібен офлайн | віддавати теку: HTML + `sw.js` поруч (same-origin) | вбудовувати SW у blob/data-URL — браузер відхилить |
| Авто-оновлення | version.json + one-button apply | вимагати ручного перевстановлення |
| Питання захисту коду | чесно: клієнт видно, секрет на сервері | обіцяти повний захист мініфікацією |
| Тестування зараз | PWA на Netlify (швидкі оновлення) | блокувати на APK перед тестом |
| «Опублікуй / завантаж / підключи мій акаунт» | підготувати й показати, що саме буде зроблено; дія — після окремого «так» | публікувати, вантажити чи підключати акаунт самостійно |
| «Віджет — це вже аплікація?» | місток до застосунку; самостійність = PWA/APK + хостинг + вхід | називати віджет повноцінною офлайн-аплікацією |
| Лише дизайн екрана чи швидкодія сторінки, без встановлення | це не пакування — передати (див. «Межі») | починати manifest, service worker чи APK |

---

## Порядок роботи
1. Уточнити шлях (**знімок / PWA / APK**) і що саме має працювати офлайн і з дозволами.
2. Перевірити secure context і походження всіх ресурсів; ліцензії ресурсів (іконки, шрифти, бібліотеки) —
   записати поруч із проєктом.
3. Зібрати мінімально, перевірити встановлення й оновлення; показати результат файлом чи посиланням під канал.
4. Зафіксувати версію, зміни й відкат; оновлення не повинно ламати збережені дані.

## Межі
- **Дизайн екрана** (кольори, шрифти, розташування; «як рідний застосунок» без встановлення) — окрема дизайн-робота
  (платформні дизайн-навички, якщо доступні), не пакування. Розділ «Генерація UI» нижче — лише для UI, що
  генерується в межах пакування.
- **Продуктивність і рендеринг у браузері** без встановлення — окрема робота з продуктивністю (в ai-lab активної
  навички немає), не встановлюваність.
- **Точкові зміни великого файла** — `surgical-code-refactoring`; браузерна перевірка локального застосунку —
  `webapp-testing`.
- **iOS-native (Swift) і чистий бекенд** — поза цією навичкою.

## Генерація UI (дизайн)
При генерації інтерфейсу застосунку:
- Обери **сміливий, цілісний напрям** (не дефолтний шаблон); спирайся на наявний дизайн-скіл, якщо є.
- **Без заглушок/placeholder'ів** і «доробимо потім» — повний робочий вивід.
- Уникай generic дефолтних шрифтів — обирай свідомо під задачу.

## Deployment quickstart (для користувача)
1. Перетягнути файл(и) на **app.netlify.com/drop** → миттєвий HTTPS
2. Відкрити посилання в Chrome → меню ⋮ → «Додати на головний екран»
3. Мікрофон/WebGPU/встановлення працюють
4. Оновлення: перетягнув новий файл + version.json → у всіх одна кнопка

## Coordinates with
- `browser-local-ai-webllm` — WebGPU запрацює після HTTPS
- `surgical-code-refactoring` — інтеграція inline-збірки в білд-процес
- `n8n-orchestrator` / `multi-provider-ai-orchestration` — фічі що пакуються в застосунок

---

---

## Share Target API — Отримання файлів з Android Share

```json
// manifest.json
{
  "share_target": {
    "action": "/share",
    "method": "POST",
    "enctype": "multipart/form-data",
    "params": {
      "title": "title",
      "text": "text",
      "url": "url",
      "files": [{"name": "media", "accept": ["image/*", ".pdf"]}]
    }
  }
}
```

```javascript
// /share route у Service Worker
self.addEventListener('fetch', event => {
  if (event.request.url.endsWith('/share') && event.request.method === 'POST') {
    event.respondWith((async () => {
      const data = await event.request.formData();
      const files = data.getAll('media');
      // обробка файлів: перевірити тип і розмір; чужий файл — недовірені дані
      return Response.redirect('/?shared=1', 303);
    })());
  }
});
```

---

## Web Push Notifications

```javascript
// Реєстрація
const reg = await navigator.serviceWorker.ready;
const sub = await reg.pushManager.subscribe({
  userVisibleOnly: true,
  applicationServerKey: urlBase64ToUint8Array(VAPID_PUBLIC_KEY)
});
// Відправ sub на сервер → збережи → push звідти

// У SW — отримання
self.addEventListener('push', e => {
  const data = e.data?.json() ?? {};
  e.waitUntil(self.registration.showNotification(data.title, {
    body: data.body, icon: '/icon-192.png', badge: '/badge-72.png'
  }));
});
```

---

## Background Sync — Офлайн Черга
> Кожна дія в черзі **ідемпотентна** (ключ дедуплікації) — повторна відправка не дублює; стан черги **видимий
> користувачу** (скільки чекає, що не пішло) — без тихої втрати.

```javascript
// Черга дій поки офлайн
async function queueAction(action) {
  const db = await openDB(); // IndexedDB
  await db.put('sync-queue', { id: crypto.randomUUID(), action }); // id = ключ дедуплікації
  if ('SyncManager' in window) {
    await navigator.serviceWorker.ready.then(r => r.sync.register('action-queue'));
  }
}
// SW обробляє при відновленні зʼєднання
self.addEventListener('sync', e => {
  if (e.tag === 'action-queue') e.waitUntil(flushQueue());
});
```

---

## 📎 Advanced Patterns (v4)

Read `references/play-store.md` WHEN you need: TWA, Bubblewrap APK, Digital Asset Links, app signing, Play submission, Capacitor, iOS limits.
Load only on demand — not proactively.

---

## Зміни
_⚠ Історична примітка: окремі ранні записи нижче мають дубльовані номери версій (артефакт злиттів). Усі записи збережено; нумерацію НЕ переписано без верифікації джерел._
- **v1.5.0** (2026-12-20) — Злиття з редакцією Muza (лише додавання): «Чесна межа перед обіцянками» (хостинг/домен/вхід — окреме «так»; нічого не публікувати, не вантажити й не підключати акаунти власника без підтвердження; віджет — місток, не аплікація); +2 [C]-факти (не-secure context і push; data-URI маніфест ≠ встановлюваність); знімок без зовнішніх запитів; збереження стану перед оновленням і мінімум встановлюваної PWA (manifest/sw.js, секрети в кеш — ніколи); підпис і ключі — власника, тест на пристрої; «Порядок роботи», «Межі», +3 рядки Behavior; валідація Share Target, ідемпотентна черга. Evals +11 (кейси 7–17); кейс 3 виправлено під [E]-факт v1.4.0. Звіт — `docs/reviews/2026-12-20-muza-merge-pwa-weekly.md`.
- **v1.4.2** (2026-09-28) — Ліцензія скіла уніфікована до **MIT** разом з усією екосистемою (директива власника). Зміна лише метаданих; поведінка й артефакт незмінні.
- **v1.4.1** (2026-07-26) — Core Rule 14 Claim-evidence: усі 6 фактів у Critical Facts отримали теги доказовості. Чесний розподіл: **[E] лише один** — «SW не вбудовується в один файл» (браузерний прогін `tests/mobile-agent-browser.mjs`, Chromium, 2026-07-24); решта — **[C]** (secure-context/Netlify, Android Studio, PWABuilder, видимість JS, ліміти планів): обґрунтовані, власного прогону під них нема. Лише тегування, тіло патернів незмінне.
- **v1.4.0** (2026-07-25) — **Виправлено Pattern 1: реєстрація SW із `blob:`-URL браузером відхиляється** (`The URL protocol of the script ('blob:…') is not supported`) — попередній фрагмент не працював. Джерело: реальний браузерний прогін (Chromium, емуляція Pixel 7) у `projects/mobile-agent` лабораторії ai-lab, 2026-07-24. Замість blob — same-origin `sw.js` із HEAD-пробою (нема файлу → застосунок працює далі без офлайн-кешу) + явний precache `location.href` (інакше сторінка кешується лише з другого відкриття). Зафіксовано межу: «повністю один файл» і справжній офлайн несумісні. Синхронізовано `description`, Critical Facts і Behavior (2 рядки); +заборона кешувати `version.json`. Виправлення хибного патерну, тіло інших патернів незмінне.
- **v1.3.3** (2026-07-19) — Self-Dev Wave 2 (аудит 2026-07-18): Core Rule secure-context підтверджено як КАНОН правила для екосистеми (дубль у webllm v1.2.4 замінено покажчиком сюди) [#46]; синхрон H1-банера (був v1.0 при 1.3.2) + `last_updated` [#21/#45]. Лише метадані; тіло незмінне.
- **v1.3.2** (2026-06-26) — Ре-верифікація: +примітка про дубль v1.2.0 (вміст збережено). Лише примітка.
- **v1.3.1** (2026-06-15) — DRY: «Протокол Збереження» → тонкий міст на канон у `melania` (де-дублювання + усунення 8-варіантного дрейфу). Поведінка незмінна — гейт той самий, джерело єдине.
- **v1.2.0** (2026-06-02) — додано `metadata`/`license`-frontmatter + явну директиву «українською-перша»; додано в Routing Map семантичного роутера. _(аудит Кластер 4: metadata + P9 + P-23)_

- **v1.1.0** (2026-06-02) — Share Target API, Web Push, Background Sync patterns.

- **v1.2.0** (2026-06-02) — Pre-Update Preservation Protocol; play-store reference (TWA, Bubblewrap, signing, Capacitor, iOS).
- **v1.3.0** (2026-06-10) — Фаза 5: I-10: правило генерації UI (сміливий напрям, без placeholder'ів/generic дефолтних шрифтів; спирається на наявний дизайн-скіл).

---
name: universal-aistudio-build-and-release
description: Майстер-скіл збірки та релізу проєктів Google AI Studio (Kotlin, Jetpack Compose, Web Applet) з інтеграцією GitHub Releases, Credential Firewall, авто-синхронізацією та вебхук-сповіщеннями для n8n. Використовуй для нативної Android/Web розробки в Google AI Studio, пакування APK/ZIP та налаштування CI/CD. НЕ використовуй для React Native / Expo збірок через EAS Build або загального серверного Docker-деплою.
version: 2.0.0
---

# Universal AI Studio Build & Release (v2.0.0)

## 1. Розмежування Тригерів
- **Сфера дії:** Нативна розробка у Google AI Studio (`Kotlin` / `Jetpack Compose` / `Web Applet`), збірка `.apk` і чистих `.zip` релізів, інтеграція з Firebase та GitHub Actions.
- **Поза межами:** React Native / Expo (`frontend-expo-architect`) та серверні мікросервіси (`microservices-docker-devops`).

---

## 2. Інженерні Стандарти Збірки
- **Синхронізація метаданих:** Обов'язкова узгодженість `metadata.json` та локальних шрифтів (`font-util`).
- **Автентифікація та безпека:** Двоконтурний `CredentialManager`, `Firebase App Check`, іменована база `Firestore`, інтеграція `Firebase.ai`.
- **Локальне шифроване сховище:** `AES-256-GCM + Room`.
- **Тестування:** Міст кешу `Robolectric SDK 36` у `/root/.m2` для стабільного офлайн/CI прогону тестів.
- **Візуальні активи:** Генерація анімованих SVG як fallback при вичерпанні квоти генерації растрових зображень.


## 3. Безпека та GitHub CI/CD Конвеєр
- **Credential Firewall (`GIT_ASKPASS`):** Категорична заборона передачі GitHub-токена у відкритих аргументах командного рядка (`ps aux`) або в `.git/config`. Використовувати ізольований у RAM скрипт `GIT_ASKPASS` у `/dev/shm`.
- **Ідемпотентний реліз-завантажувач:** Автоматична заміна старих однойменних `.apk`/`.zip` асетів у GitHub Releases при повторному релізі (уникнення помилки `422 Unprocessable Entity`).
- **Одно-екземплярний демон `flock`:** Запобігання колізіям при авто-синхронізації.
- **Збереження стану Workflow:** Запис `.github/workflows/aistudio-ci-release.yml` та маніфесту `.aistudio/workflow-state.json` для продовження CI/CD після завершення ефемерного контейнера, із можливістю вебхук-сповіщення у `n8n` (Telegram-публікація `.apk`).
- **Гігієна пакування:** Обов'язкове виключення `__pycache__/` та `*.pyc` при збірці `.zip`.
